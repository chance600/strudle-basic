#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Tuple
import re


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def safe_iter_functions(functions_dir: Path) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    if not functions_dir.exists():
        return items
    for p in functions_dir.glob("*.json"):
        try:
            obj = load_json(p)
            name = p.name
            if isinstance(obj, dict) and (obj.get("type") == "function_catalog" or "function_catalog" in name):
                # Prefer 'functions' key, fallback to 'items' or nested catalogs
                fns = obj.get("functions") or obj.get("items") or []
                if isinstance(fns, list):
                    items.extend(fns)
                else:
                    # Sometimes nested under 'catalog'
                    catalog = obj.get("catalog") or {}
                    nested = catalog.get("functions") or []
                    if isinstance(nested, list):
                        items.extend(nested)
            elif isinstance(obj, dict):
                items.append(obj)
            elif isinstance(obj, list):
                items.extend(obj)
        except Exception:
            continue
    return items


def group_functions(functions: List[Dict[str, Any]]) -> Dict[str, Dict[str, List[Dict[str, Any]]]]:
    grouped: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
    for fn in functions:
        domain = (fn.get("domain") or fn.get("source_type") or "unknown").lower()
        category = (fn.get("category") or "uncategorized").lower()
        grouped.setdefault(domain, {}).setdefault(category, []).append(fn)
    return grouped


def fn_signature(fn: Dict[str, Any]) -> str:
    name = fn.get("name") or fn.get("symbol") or "<unknown>"
    args = fn.get("args") or fn.get("parameters") or []
    if isinstance(args, list):
        arg_str = ", ".join([a if isinstance(a, str) else (a.get("name") or str(a)) for a in args])
    elif isinstance(args, dict):
        arg_str = ", ".join(list(args.keys()))
    else:
        arg_str = ""
    return f"{name}({arg_str})"


def fn_example(fn: Dict[str, Any]) -> str:
    examples = fn.get("examples") or fn.get("example") or []
    if isinstance(examples, list) and examples:
        ex = examples[0]
    elif isinstance(examples, str):
        ex = examples
    else:
        ex = ""
    if not ex:
        return ""
    # Infer language from domain
    domain = (fn.get("domain") or fn.get("source_type") or "").lower()
    lang = ""
    if domain == "supercollider":
        lang = "supercollider"
    elif domain in ("hydra", "strudel"):
        lang = "javascript"
    return f"```{lang}\n{ex}\n```\n"


def render_cheatsheet(domain: str, by_category: Dict[str, List[Dict[str, Any]]]) -> str:
    lines: List[str] = []
    title = domain.capitalize()
    lines.append(f"# {title} Cheatsheet\n")
    lines.append("> Auto-generated from enhanced function catalog.\n\n")
    # Table of contents
    lines.append("## Categories\n")
    for cat in sorted(by_category.keys()):
        anchor = cat.replace(" ", "-")
        lines.append(f"- [{cat}](#{anchor})")
    lines.append("\n")
    for cat in sorted(by_category.keys()):
        anchor = cat.replace(" ", "-")
        lines.append(f"## {cat}\n")
        for fn in sorted(by_category[cat], key=lambda x: (x.get("name") or "").lower()):
            sig = fn_signature(fn)
            desc = fn.get("description") or fn.get("doc") or ""
            lines.append(f"- `{sig}` — {desc}")
            ex_md = fn_example(fn)
            if ex_md:
                lines.append(ex_md)
        lines.append("\n")
    return "\n".join(lines)


def extract_ops_from_dir(root_dir: Path, domain: str) -> List[Dict[str, Any]]:
    """
    Deterministically scan authentic domain docs to collect operator tokens and
    produce minimal function entries. Only `.md`, `.html`, and `.txt` files are scanned.
    """
    if not root_dir.exists():
        return []
    ops: set[str] = set()
    pattern_method = re.compile(r"\.\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
    pattern_func = re.compile(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
    for p in root_dir.rglob("*"):
        if not p.is_file():
            continue
        if not any(str(p).endswith(ext) for ext in (".md", ".html", ".txt")):
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for m in pattern_method.finditer(text):
            ops.add(m.group(1))
        for m in pattern_func.finditer(text):
            ops.add(m.group(1))
    # Build minimal function catalog entries
    entries: List[Dict[str, Any]] = []
    for op in sorted(ops):
        entries.append({
            "domain": domain,
            "category": domain,
            "name": op,
            "description": "",
            "examples": [],
        })
    return entries


def main():
    parser = argparse.ArgumentParser(description="Generate Markdown cheatsheets from enhanced function catalog.")
    parser.add_argument("--processed-dir", default="data/processed", help="Path to processed output directory")
    parser.add_argument("--output-dir", default="docs/cheatsheets", help="Directory to write cheatsheets")
    parser.add_argument("--supplemental-strudel-dir", default="data/raw/strudel_docs", help="Optional path to authentic Strudel docs to supplement the cheatsheet")
    args = parser.parse_args()

    processed_dir = Path(args.processed_dir)
    functions_dir = processed_dir / "functions"
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    functions = safe_iter_functions(functions_dir)
    # Supplemental Strudel ops from authentic raw docs to improve coverage
    strudel_root = Path(args.supplemental_strudel_dir)
    if strudel_root.exists():
        supplemental = extract_ops_from_dir(strudel_root, domain="strudel")
        # Deduplicate by name+domain
        seen = {(f.get("domain"), f.get("name")) for f in functions}
        for entry in supplemental:
            key = (entry.get("domain"), entry.get("name"))
            if key not in seen:
                functions.append(entry)
    grouped = group_functions(functions)
    written = []
    for domain, by_category in grouped.items():
        if domain == "unknown":
            continue
        md = render_cheatsheet(domain, by_category)
        out_path = output_dir / f"{domain}.md"
        out_path.write_text(md, encoding="utf-8")
        written.append(str(out_path))

    print("Cheatsheets generated:")
    for w in written:
        print(f"- {w}")
    if not written:
        print("No cheatsheets generated (no functions found).")


if __name__ == "__main__":
    main()