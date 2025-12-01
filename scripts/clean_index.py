#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def is_metadata_only(chunk: Dict[str, Any], flags_map: Optional[Dict[str, Dict[str, Any]]] = None) -> bool:
    # Prefer validation_report flags if available
    cid = chunk.get("chunk_id")
    if flags_map and cid and cid in flags_map:
        flags = flags_map[cid]
        if isinstance(flags, dict) and flags.get("metadata_only") is True:
            return True
        # If validation explicitly says not metadata_only, respect it
        if isinstance(flags, dict) and flags.get("metadata_only") is False:
            return False
    # Fallback heuristic: require multiple weak signals before pruning
    content = chunk.get("content", "") or ""
    meta = chunk.get("metadata", {}) or {}
    code_blocks = meta.get("code_blocks", []) or []
    functions = chunk.get("functions", []) or []
    has_code = len(code_blocks) > 0 or ("```" in content)
    short = len(content.strip()) < 120  # stricter threshold
    return (not functions) and (not has_code) and short


def normalize_code_tags(chunk: Dict[str, Any]) -> Dict[str, Any]:
    # Ensure language tags for known domains in code_blocks metadata
    meta = chunk.get("metadata", {}) or {}
    code_blocks = meta.get("code_blocks", []) or []
    source_type = (chunk.get("source_type") or meta.get("domain") or "").lower()
    default_lang = None
    if source_type == "supercollider":
        default_lang = "supercollider"
    elif source_type == "hydra":
        default_lang = "javascript"
    elif source_type == "strudel":
        default_lang = "javascript"
    # Add language tags where missing
    normalized = []
    for cb in code_blocks:
        if isinstance(cb, dict):
            lang = cb.get("language")
            if not lang and default_lang:
                cb["language"] = default_lang
        normalized.append(cb)
    meta["code_blocks"] = normalized
    chunk["metadata"] = meta
    return chunk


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


def clean_index(processed_dir: Path) -> Dict[str, Any]:
    indexes_dir = processed_dir / "indexes"
    chunks_dir = processed_dir / "chunks"
    index_path = indexes_dir / "content_index.json"
    raw_index = load_json(index_path)

    # Index may be an object with 'chunks' or a raw array of entries
    if isinstance(raw_index, dict) and "chunks" in raw_index:
        index_entries = raw_index["chunks"]
    else:
        index_entries = raw_index

    flags_map = load_flags_map(processed_dir)
    kept_entries: List[Dict[str, Any]] = []
    pruned = 0
    normalized_count = 0

    for entry in index_entries:
        # Prefer locating chunk by its id (authoritative filename)
        cid = entry.get("chunk_id")
        chunk_path = chunks_dir / f"{cid}.json" if cid else None
        # Fallback to source_file mapping only if chunk_id is missing
        if not chunk_path or not chunk_path.exists():
            source_file = entry.get("source_file") or entry.get("file")
            if not source_file:
                pruned += 1
                continue
            # Attempt to map raw source to a chunk filename by basename
            candidate = chunks_dir / Path(source_file).name
            chunk_path = candidate if candidate.exists() else None
        if not chunk_path.exists():
            pruned += 1
            continue
        chunk = load_json(chunk_path)
        if is_metadata_only(chunk, flags_map):
            pruned += 1
            continue
        # Normalize code tags
        chunk = normalize_code_tags(chunk)
        # Save normalization back to chunk file
        save_json(chunk_path, chunk)
        normalized_count += 1
        kept_entries.append(entry)

    clean_index = {
        "chunks": kept_entries,
        "summary": {
            "total_indexed": len(index_entries),
            "kept": len(kept_entries),
            "pruned": pruned,
            "normalized": normalized_count,
        },
    }
    return clean_index


def main():
    parser = argparse.ArgumentParser(description="Clean content index by pruning metadata-only chunks and normalizing code tags.")
    parser.add_argument("--processed-dir", default="data/processed", help="Path to processed output directory")
    parser.add_argument("--output", default=None, help="Output path for cleaned index (default: indexes/content_index_clean.json)")
    args = parser.parse_args()

    processed_dir = Path(args.processed_dir)
    output_path = Path(args.output) if args.output else processed_dir / "indexes" / "content_index_clean.json"

    result = clean_index(processed_dir)
    save_json(output_path, result)
    print("Cleaning completed:")
    print(json.dumps(result["summary"], indent=2))
    print(f"Clean index written to {output_path}")


if __name__ == "__main__":
    main()