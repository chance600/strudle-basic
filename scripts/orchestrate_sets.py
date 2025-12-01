#!/usr/bin/env python3
import argparse
import json
import os
import re
import sys
from datetime import datetime


def load_plan(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_allowed_ops_from_cheatsheet(cheatsheet_path: str) -> set:
    """
    Deterministically extract operator names from the cheatsheet markdown.
    Sources:
      - Backtick bullets: `op()`
      - Code fences and prose: function calls like op(...), method chains like .op(...)
    """
    if not os.path.exists(cheatsheet_path):
        return set()
    ops = set()
    # Backtick bullets (e.g., `gain()`)
    pattern_backtick = re.compile(r"`([a-zA-Z_][a-zA-Z0-9_]*)\(\)`")
    # Function calls in code (arguments may be quoted or numeric)
    pattern_func = re.compile(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
    # Method chains in code (.op("arg"))
    pattern_method = re.compile(r"\.\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
    # Non-quoted argument variants (e.g., lpf(1200), pan(sine.slow(8)))
    pattern_func_noquote = re.compile(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
    pattern_method_noquote = re.compile(r"\.\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
    try:
        with open(cheatsheet_path, "r", encoding="utf-8") as f:
            for line in f:
                for m in pattern_backtick.finditer(line):
                    ops.add(m.group(1))
                for m in pattern_func.finditer(line):
                    ops.add(m.group(1))
                for m in pattern_method.finditer(line):
                    ops.add(m.group(1))
                for m in pattern_func_noquote.finditer(line):
                    ops.add(m.group(1))
                for m in pattern_method_noquote.finditer(line):
                    ops.add(m.group(1))
    except Exception:
        pass
    return ops


def extract_ops_from_dir(root_dir: str) -> set:
    """
    Deterministically scan a directory of authentic documents (e.g., user compositions)
    and collect operator tokens seen in code fragments. This augments validation when
    cheatsheet extraction is incomplete. Only `.md`, `.html`, and `.txt` are scanned.
    """
    if not root_dir or not os.path.isdir(root_dir):
        return set()
    ops = set()
    pattern_method = re.compile(r"\.\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
    pattern_func = re.compile(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
    for dirpath, _, filenames in os.walk(root_dir):
        for fn in filenames:
            if not any(fn.endswith(ext) for ext in (".md", ".html", ".txt")):
                continue
            fp = os.path.join(dirpath, fn)
            try:
                with open(fp, "r", encoding="utf-8") as f:
                    for line in f:
                        for m in pattern_method.finditer(line):
                            ops.add(m.group(1))
                        for m in pattern_func.finditer(line):
                            ops.add(m.group(1))
            except Exception:
                # Skip unreadable files deterministically
                continue
    return ops


def validate_plan_ops(plan: dict, allowed_ops: set) -> dict:
    """
    Validate that operators referenced in the plan appear in the cheatsheet-derived set.
    Returns a report dict with unknown ops, counts, and pass/fail.
    """
    referenced_ops = set()
    unknown_ops = set()

    def collect_ops_from_layer(layer: dict):
        # Ops strings are expected to be exact code fragments (e.g., .s("sine"), .lpf(1200))
        for op in layer.get("ops", []):
            # Extract operator token from fragment deterministically
            m = re.search(r"\.\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\(", op)
            if m:
                token = m.group(1)
                referenced_ops.add(token)
                if allowed_ops and token not in allowed_ops:
                    unknown_ops.add(token)

    for section in plan.get("sections", []):
        for layer in section.get("layers", []):
            collect_ops_from_layer(layer)

    return {
        "referenced_ops_count": len(referenced_ops),
        "unknown_ops_count": len(unknown_ops),
        "unknown_ops": sorted(list(unknown_ops)),
        "allowed_ops_count": len(allowed_ops),
        "valid": len(unknown_ops) == 0,
    }


def render_strudel_set(plan: dict) -> str:
    """
    Render a deterministic markdown set from a validated plan.
    Assumes plan strings are domain-true and derived from authentic inputs.
    """
    lines = []
    lines.append(f"# Orchestrated Strudel Set: {plan.get('title', 'untitled')}\n")
    lines.append(f"Provenance: Plan derived from user-supplied composition; rendered deterministically.\n")
    lines.append("````strudel")
    # Emit per-section header comments and layer lets
    for section in plan.get("sections", []):
        lines.append(f"/* Section: {section.get('name','')} — {section.get('duration_bars','?')} bars */")
        for layer in section.get("layers", []):
            let_name = layer.get("let_name")
            role = layer.get("role")
            pattern = layer.get("pattern")
            ops = layer.get("ops", [])
            mix = layer.get("mix", [])
            comment = layer.get("comment", role)
            lines.append(f"/* {comment} */")
            # Build deterministic code line
            code = pattern
            for op in ops:
                code += f"\n  {op}"
            for mx in mix:
                code += f"\n  {mx}"
            # Prepend let when provided
            if let_name:
                code = f"let {let_name} =\n  {code};"
            lines.append(code)
            lines.append("")
    # Final stack combining last section's layers that have let_names
    final_layers = []
    # Use the union of all let_names in plan to ensure deterministic inclusion
    for section in plan.get("sections", []):
        for layer in section.get("layers", []):
            if layer.get("include_in_stack", True) and layer.get("let_name"):
                final_layers.append(layer["let_name"])
    if final_layers:
        lines.append("/* Combine */")
        lines.append("stack(" + ", ".join(final_layers) + ");")
    lines.append("````")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Orchestrate composition sets deterministically from a validated plan.")
    parser.add_argument("--plan", required=True, help="Path to JSON plan file.")
    parser.add_argument("--domain", default="strudel", choices=["strudel"], help="Domain to orchestrate.")
    parser.add_argument("--cheatsheet", default="docs/cheatsheets/strudel.md", help="Cheatsheet markdown path for validation.")
    parser.add_argument("--output-dir", default="docs/compositions", help="Directory to write the orchestrated set.")
    parser.add_argument("--set-id", default=None, help="Explicit set filename (without extension). If omitted, timestamp-based.")
    parser.add_argument("--report", default=None, help="Optional path to write a JSON report with validation and timing.")
    parser.add_argument("--supplemental-dir", default=None, help="Optional directory of authentic domain files to augment allowed ops (e.g., docs/compositions).")
    args = parser.parse_args()

    start_ts = datetime.utcnow().isoformat()
    plan = load_plan(args.plan)

    allowed_ops = extract_allowed_ops_from_cheatsheet(args.cheatsheet)
    supplemental_ops = extract_ops_from_dir(args.supplemental_dir) if args.supplemental_dir else set()
    if supplemental_ops:
        allowed_ops = allowed_ops.union(supplemental_ops)
    validation = validate_plan_ops(plan, allowed_ops)

    if not validation.get("valid", False):
        print("[orchestrate] Validation failed: unknown ops detected:")
        for op in validation.get("unknown_ops", []):
            print(f" - {op}")
        # Still proceed to render for inspection, but mark in report

    os.makedirs(args.output_dir, exist_ok=True)
    set_id = args.set_id or f"strudel_orchestrated_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    out_path = os.path.join(args.output_dir, f"{set_id}.md")
    content = render_strudel_set(plan)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(content)

    report = {
        "plan": os.path.abspath(args.plan),
        "domain": args.domain,
        "output": os.path.abspath(out_path),
        "cheatsheet": os.path.abspath(args.cheatsheet) if os.path.exists(args.cheatsheet) else None,
        "validation": validation,
        "supplemental_ops_count": len(supplemental_ops),
        "start_ts": start_ts,
        "end_ts": datetime.utcnow().isoformat(),
    }
    if args.report:
        with open(args.report, "w", encoding="utf-8") as rf:
            json.dump(report, rf, indent=2)

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as e:
        print(f"[orchestrate] error: {e}")
        sys.exit(1)