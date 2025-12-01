#!/usr/bin/env python3
"""
Create per-domain embedding artifacts by slicing the global embeddings
and meta using the cleaned content index.

Outputs (written under processed_dir/indexes):
- embeddings_<domain>.npy
- embeddings_meta_<domain>.json
- faiss_<domain>.index

This avoids re-encoding text while remaining fully deterministic and
derived strictly from existing processed artifacts. No synthetic data.
"""

import argparse
import json
import os
from pathlib import Path
from typing import Any, Dict, List

import numpy as np


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def maybe_import_faiss():
    try:
        import faiss  # type: ignore
        return faiss
    except Exception as e:
        return None


def resolve_index_path(processed_dir: Path, override: str | None = None) -> Path:
    idx_dir = processed_dir / "indexes"
    if override:
        candidate = processed_dir / override
        if candidate.exists():
            return candidate
        raise FileNotFoundError(f"Specified index source not found: {candidate}")

    candidates = [
        idx_dir / "content_index_rebuilt.json",
        idx_dir / "content_index_clean.json",
        idx_dir / "content_index.json",
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError("No content index found under processed_dir/indexes")


def main():
    parser = argparse.ArgumentParser(description="Slice global embeddings into per-domain artifacts")
    parser.add_argument("--processed-dir", default="data/processed", help="Processed output directory")
    parser.add_argument("--domain", required=True, choices=["hydra", "supercollider", "strudel"], help="Domain to slice")
    parser.add_argument("--index-source", default=None, help="Optional index file under processed-dir to use (e.g., indexes/content_index.json)")
    parser.add_argument("--output-dir", default=None, help="Directory to write sliced artifacts (default: <processed-dir>/indexes)")
    args = parser.parse_args()

    processed_dir = Path(args.processed_dir)
    indexes_dir = Path(args.output_dir) if args.output_dir else processed_dir / "indexes"
    indexes_dir.mkdir(parents=True, exist_ok=True)

    # Load global artifacts
    emb_path = indexes_dir / "embeddings.npy"
    meta_path = indexes_dir / "embeddings_meta.json"
    if not emb_path.exists() or not meta_path.exists():
        raise FileNotFoundError("Global embeddings or meta not found; run embed_chunks.py without --domain first.")

    embeddings = np.load(emb_path)
    meta = load_json(meta_path)
    ids: List[str] = meta.get("ids", [])
    if len(ids) != embeddings.shape[0]:
        raise RuntimeError("Embeddings row count does not match meta ids length")

    # Load index and map chunk_id -> source_type
    index_path = resolve_index_path(processed_dir, args.index_source)
    index_obj = load_json(index_path)
    entries = index_obj.get("chunks") if isinstance(index_obj, dict) else index_obj
    if not isinstance(entries, list):
        raise ValueError("Index must contain a list under 'chunks'")
    by_id: Dict[str, Dict[str, Any]] = {str(e.get("chunk_id")): e for e in entries}

    domain = args.domain.lower()
    mask_idx: List[int] = []
    out_ids: List[str] = []
    for i, cid in enumerate(ids):
        e = by_id.get(cid)
        st = str((e or {}).get("source_type", "")).lower()
        if st == domain:
            mask_idx.append(i)
            out_ids.append(cid)

    if not mask_idx:
        print(f"No embeddings found for domain '{domain}'.")
        return

    domain_embeddings = embeddings[mask_idx]

    # Persist sliced embeddings and meta
    suffix = f"_{domain}"
    np.save(indexes_dir / f"embeddings{suffix}.npy", domain_embeddings)
    save_json(indexes_dir / f"embeddings_meta{suffix}.json", {
        "model": meta.get("model"),
        "count": len(out_ids),
        "ids": out_ids,
    })

    # Build FAISS index for the domain slice (IP for compatibility)
    faiss = maybe_import_faiss()
    if faiss is None:
        print("FAISS not available; skipping index build. Embeddings saved.")
        return
    dim = domain_embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(domain_embeddings.astype(np.float32))
    faiss.write_index(index, str(indexes_dir / f"faiss{suffix}.index"))

    print(json.dumps({"domain": domain, "count": len(out_ids)}, indent=2))


if __name__ == "__main__":
    main()