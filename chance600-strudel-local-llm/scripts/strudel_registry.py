import os
import re
import json
from pathlib import Path

def extract_functions_from_html(html):
    text = re.sub(r"<[^>]+>", "\n", html)
    candidates = set()
    for token in re.findall(r"\b[a-zA-Z_][a-zA-Z0-9_]*\s*\(", text):
        candidates.add(token.split("(")[0].strip())
    for token in re.findall(r"\.[a-zA-Z_][a-zA-Z0-9_]*\s*\(", text):
        candidates.add(token[1:].split("(")[0].strip())
    blacklist = {"if", "for", "while", "switch", "function", "return", "class", "console"}
    funcs = [c for c in candidates if c not in blacklist and len(c) >= 2]
    return sorted(set(funcs))

def build_registry(raw_dir):
    registry = {
        "domain": "strudel",
        "sources": [],
        "functions": {}
    }
    for p in sorted(Path(raw_dir).glob("doc_*.html")):
        try:
            html = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        names = extract_functions_from_html(html)
        registry["sources"].append(str(p))
        for n in names:
            entry = registry["functions"].get(n) or {"name": n, "examples": [], "docs": []}
            if len(entry["examples"]) < 8:
                snippets = re.findall(rf"(^|\n)[^\n]*{re.escape(n)}\s*\([^\n]*\)[^\n]*", html)
                for s in snippets:
                    snippet = s[1] if isinstance(s, tuple) else s
                    cleaned = re.sub(r"<[^>]+>", "", snippet).strip()
                    if cleaned and cleaned not in entry["examples"]:
                        entry["examples"].append(cleaned[:200])
            entry["docs"].append(str(p))
            registry["functions"][n] = entry
    return registry

def merge_cheatsheet(registry, cheatsheet_path="docs/cheatsheets/strudel.md"):
    p = Path(cheatsheet_path)
    if not p.exists():
        return
    text = p.read_text(encoding="utf-8", errors="ignore")
    names = set(re.findall(r"`([a-zA-Z_][a-zA-Z0-9_]*)\s*\(", text))
    for n in names:
        entry = registry["functions"].get(n) or {"name": n, "examples": [], "docs": []}
        if cheatsheet_path not in entry["docs"]:
            entry["docs"].append(cheatsheet_path)
        registry["functions"][n] = entry
    baseline = [
        "s","n","note","fast","slow","gain","pan","lpf","hpf","crush","shape",
        "stack","jux","xfade","hush","legato","echo","delay","coarse","cutoff"
    ]
    for n in baseline:
        entry = registry["functions"].get(n) or {"name": n, "examples": [], "docs": []}
        registry["functions"][n] = entry

def main():
    raw_dir = os.environ.get("STRUDEL_RAW_DIR", "data/raw/strudel_docs")
    out_path = os.environ.get("STRUDEL_REGISTRY_OUT", "data/processed/indexes/strudel_functions.json")
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    registry = build_registry(raw_dir)
    merge_cheatsheet(registry)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(registry, f, ensure_ascii=False, indent=2)
    print(out_path)

if __name__ == "__main__":
    main()
