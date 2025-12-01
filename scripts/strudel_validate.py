import sys
import json
import re

def load_registry(path):
    with open(path, "r", encoding="utf-8") as f:
        obj = json.load(f)
    return set(obj.get("functions", {}).keys())

def strip_strings(code):
    return re.sub(r"(['\"]).*?\1", "", code, flags=re.DOTALL)

def strip_comments(code):
    code = re.sub(r"/\*[\s\S]*?\*/", "", code)
    code = re.sub(r"//.*", "", code)
    return code

def find_calls(code):
    code_no_str = strip_comments(strip_strings(code))
    names = set()
    for m in re.findall(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\(", code_no_str):
        names.add(m)
    for m in re.findall(r"\.([a-zA-Z_][a-zA-Z0-9_]*)\s*\(", code_no_str):
        names.add(m)
    return names

def main():
    if len(sys.argv) < 3:
        print("usage: strudel_validate.py REGISTRY_JSON CODE_FILE")
        sys.exit(2)
    registry_path = sys.argv[1]
    code_path = sys.argv[2]
    registry = load_registry(registry_path)
    try:
        wl = json.load(open("docs/editor/registry_whitelist.json", "r", encoding="utf-8"))
        for name in wl.get("macros", []):
            registry.add(name)
    except Exception:
        pass
    code = open(code_path, "r", encoding="utf-8").read()
    calls = find_calls(code)
    unknown = sorted([c for c in calls if c not in registry])
    result = {
        "code_file": code_path,
        "unknown": unknown,
        "unknown_count": len(unknown),
        "total_calls": len(calls)
    }
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
