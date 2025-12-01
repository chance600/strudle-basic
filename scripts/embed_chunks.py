#!/usr/bin/env python3
import argparse
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_text_for_chunk(chunk_path: Path) -> str:
    obj = load_json(chunk_path)
    content = obj.get("content") or ""
    meta = obj.get("metadata", {}) or {}
    code_blocks = meta.get("code_blocks", []) or []
    if not isinstance(code_blocks, list):
        code_blocks = []
    codes = []
    for cb in code_blocks:
        if isinstance(cb, dict):
            code = cb.get("code") or ""
            if code:
                codes.append(code)
    # Combine content with code to form embedding text
    combined = content
    if codes:
        combined += "\n\n" + "\n\n".join(codes)
    return combined.strip()


def maybe_import_models():
    try:
        from sentence_transformers import SentenceTransformer
    except Exception:
        SentenceTransformer = None  # type: ignore
    try:
        import faiss  # type: ignore
    except Exception:
        faiss = None  # type: ignore
    return SentenceTransformer, faiss


def build_embeddings(chunks: List[Dict[str, Any]], model_name: str) -> Tuple[np.ndarray, List[str]]:
    SentenceTransformer, _ = maybe_import_models()
    if SentenceTransformer is None:
        raise RuntimeError("sentence-transformers not available; please install dependencies.")
    model = SentenceTransformer(model_name)
    texts = [c["text"] for c in chunks]
    # bge/e5 prefer normalized embeddings
    embeddings = model.encode(texts, batch_size=64, show_progress_bar=True, normalize_embeddings=True)
    return np.array(embeddings, dtype=np.float32), [c["chunk_id"] for c in chunks]


def build_faiss_index(embeddings: np.ndarray):
    _, faiss = maybe_import_models()
    if faiss is None:
        return None
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)
    return index


def main():
    parser = argparse.ArgumentParser(description="Embed cleaned chunks and optionally build FAISS index.")
    parser.add_argument("--processed-dir", default="data/processed", help="Path to processed output directory")
    parser.add_argument("--index-source", default="indexes/content_index_rebuilt.json", help="Index file listing chunks to embed")
    parser.add_argument("--model", default="BAAI/bge-small-en", help="SentenceTransformer model name")
    parser.add_argument("--output-dir", default=None, help="Output directory for embeddings and index (default: data/processed/indexes)")
    parser.add_argument("--domain", default=None, choices=["hydra", "supercollider", "strudel"], help="Optional domain filter (source_type) to build a per-domain index")
    parser.add_argument("--source", default="index", choices=["index", "chunks"], help="Use index file or scan chunks directory directly")
    parser.add_argument("--no-faiss", action="store_true", help="Skip building FAISS index; still persist embeddings and meta")
    args = parser.parse_args()

    processed_dir = Path(args.processed_dir)
    indexes_dir = processed_dir / "indexes"
    output_dir = Path(args.output_dir) if args.output_dir else indexes_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    chunks_to_embed: List[Dict[str, Any]] = []
    start = time.time()
    if args.source == "index":
        index_path = processed_dir / args.index_source
        if not index_path.exists():
            raise FileNotFoundError(f"Index source not found: {index_path}")
        index_obj = load_json(index_path)
        entries = index_obj.get("chunks") if isinstance(index_obj, dict) else index_obj
        if not isinstance(entries, list):
            raise ValueError("Index entries must be a list")

        # Optional filter by domain
        if args.domain:
            dom = str(args.domain).lower()
            before = len(entries)
            entries = [e for e in entries if str(e.get("source_type", "")).lower() == dom]
            print(f"Filtering entries by domain '{dom}': {before} -> {len(entries)}")

        for e in entries:
            sid = e.get("source_file")
            cid = e.get("chunk_id")
            if not sid or not cid:
                continue
            chunk_path = Path(sid)
            if not chunk_path.exists():
                continue
            text = get_text_for_chunk(chunk_path)
            if not text:
                continue
            chunks_to_embed.append({"chunk_id": cid, "text": text, "source_type": e.get("source_type")})
    else:
        # Scan chunks directory and filter by source_type
        chunks_dir = processed_dir / "chunks"
        if not chunks_dir.exists():
            raise FileNotFoundError(f"Chunks directory not found: {chunks_dir}")
        dom = str(args.domain).lower() if args.domain else None
        count_all = 0
        for p in chunks_dir.glob("*.json"):
            try:
                obj = load_json(p)
            except Exception:
                continue
            count_all += 1
            st = str(obj.get("source_type", "")).lower()
            if dom and st != dom:
                continue
            cid = obj.get("chunk_id")
            text = get_text_for_chunk(p)
            if not cid or not text:
                continue
            chunks_to_embed.append({"chunk_id": cid, "text": text, "source_type": st})
        if dom:
            print(f"Scanned chunks for domain '{dom}': {count_all} scanned, {len(chunks_to_embed)} prepared with text")

    if not chunks_to_embed:
        print("No chunks with text found to embed.")
        return

    print(f"Preparing {len(chunks_to_embed)} chunks for embedding...")
    try:
        embeddings, ids = build_embeddings(chunks_to_embed, args.model)
    except RuntimeError as err:
        print(f"Embedding skipped: {err}")
        return

    # Build FAISS index
    index = None
    if not args.no_faiss:
        index = build_faiss_index(embeddings)

    # Persist artifacts
    suffix = f"_{args.domain.lower()}" if args.domain else ""
    if index is not None:
        import faiss  # type: ignore
        faiss_out = output_dir / f"faiss{suffix}.index"
        faiss.write_index(index, str(faiss_out))
    npy_out = output_dir / f"embeddings{suffix}.npy"
    np.save(npy_out, embeddings)
    meta = {
        "model": args.model,
        "count": len(ids),
        "ids": ids,
        "created_at": int(time.time()),
    }
    save_json(output_dir / f"embeddings_meta{suffix}.json", meta)

    dur = time.time() - start
    print("Embedding completed:")
    print(json.dumps({"count": len(ids), "duration_sec": round(dur, 2)}, indent=2))
    print(f"Artifacts written to {output_dir} (suffix='{suffix}')")


if __name__ == "__main__":
    main()