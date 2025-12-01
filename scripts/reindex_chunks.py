#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_flags_map(processed_dir: Path) -> Dict[str, Dict[str, Any]]:
    report_path = processed_dir / "validation_report.json"
    if not report_path.exists():
        return {}
    try:
        report = load_json(report_path)
        items = report.get("items") or []
        out: Dict[str, Dict[str, Any]] = {}
        for it in items:
            cid = it.get("chunk_id")
            flags = it.get("flags") or {}
            if cid:
                out[cid] = flags
        return out
    except Exception:
        return {}


def is_metadata_only(chunk: Dict[str, Any], flags_map: Optional[Dict[str, Dict[str, Any]]] = None) -> bool:
    cid = chunk.get("chunk_id")
    if flags_map and cid and cid in flags_map:
        flags = flags_map[cid]
        if isinstance(flags, dict) and flags.get("metadata_only") is True:
            return True
        if isinstance(flags, dict) and flags.get("metadata_only") is False:
            return False
    content = chunk.get("content", "") or ""
    meta = chunk.get("metadata", {}) or {}
    code_blocks = meta.get("code_blocks", []) or []
    if not isinstance(code_blocks, list):
        code_blocks = []
    functions = chunk.get("functions", []) or []
    has_code = len(code_blocks) > 0 or ("```" in content)
    short = len(content.strip()) < 120
    return (not functions) and (not has_code) and short


def build_index(processed_dir: Path) -> Dict[str, Any]:
    chunks_dir = processed_dir / "chunks"
    flags_map = load_flags_map(processed_dir)
    entries: List[Dict[str, Any]] = []
    kept = 0
    pruned = 0
    for p in chunks_dir.glob("*.json"):
        try:
            chunk = load_json(p)
        except Exception:
            pruned += 1
            continue
        cid = chunk.get("chunk_id")
        flags = flags_map.get(cid, {})
        if is_metadata_only(chunk, flags_map):
            pruned += 1
            continue
        entry = {
            "chunk_id": cid,
            "content_type": chunk.get("content_type"),
            "source_type": chunk.get("source_type"),
            "keywords": chunk.get("keywords", []),
            "source_file": str(p),
            "metadata": chunk.get("metadata", {}),
        }
        entries.append(entry)
        kept += 1
    return {
        "chunks": entries,
        "summary": {
            "kept": kept,
            "pruned": pruned,
            "total": kept + pruned,
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Rebuild content index from chunk files using validation flags to exclude metadata-only.")
    parser.add_argument("--processed-dir", default="data/processed", help="Path to processed output directory")
    parser.add_argument("--output", default=None, help="Output path for rebuilt index (default: indexes/content_index_rebuilt.json)")
    args = parser.parse_args()

    processed_dir = Path(args.processed_dir)
    output_path = Path(args.output) if args.output else processed_dir / "indexes" / "content_index_rebuilt.json"

    result = build_index(processed_dir)
    save_json(output_path, result)
    print("Reindex completed:")
    print(json.dumps(result["summary"], indent=2))
    print(f"Rebuilt index written to {output_path}")


if __name__ == "__main__":
    main()