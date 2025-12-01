#!/usr/bin/env python3
import argparse
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def maybe_load_faiss(index_path: Path):
    try:
        import faiss
        index = faiss.read_index(str(index_path))
        return faiss, index
    except Exception:
        return None, None


def load_embeddings_meta(meta_path: Path) -> Dict[str, Any]:
    return load_json(meta_path)


def embed_query(query: str, model_name: str):
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(model_name)
        vec = model.encode([query], normalize_embeddings=True)
        return np.array(vec, dtype=np.float32)
    except Exception:
        return None


def keyword_score(entry: Dict[str, Any], query_terms: List[str]) -> float:
    # Simple keyword scoring over keywords and metadata fields
    score = 0.0
    kws = entry.get("keywords", []) or []
    text_fields = []
    meta = entry.get("metadata", {}) or {}
    for k in ("title", "url", "doc_id"):
        v = meta.get(k)
        if isinstance(v, str):
            text_fields.append(v.lower())
    for term in query_terms:
        t = term.lower()
        score += sum(1.0 for kw in kws if isinstance(kw, str) and t in kw.lower())
        score += sum(1.0 for tf in text_fields if t in tf)
    return score


def main():
    parser = argparse.ArgumentParser(description="Search processed corpus via semantic + keyword hybrid.")
    parser.add_argument("--processed-dir", default="data/processed", help="Path to processed output directory")
    parser.add_argument("--index", default="indexes/content_index_rebuilt.json", help="Index file to search")
    parser.add_argument("--faiss", default="indexes/faiss.index", help="FAISS index file (optional)")
    parser.add_argument("--meta", default="indexes/embeddings_meta.json", help="Embeddings meta file (optional)")
    parser.add_argument("--model", default="BAAI/bge-small-en", help="Model used for query embedding")
    parser.add_argument("--query", required=True, help="Search query")
    parser.add_argument("--k", type=int, default=10, help="Number of results to return")
    args = parser.parse_args()

    processed_dir = Path(args.processed_dir)
    index_path = processed_dir / args.index
    entries_obj = load_json(index_path)
    entries = entries_obj.get("chunks") if isinstance(entries_obj, dict) else entries_obj
    if not isinstance(entries, list):
        raise ValueError("Index must contain a list of entries")

    start = time.time()
    faiss_mod, faiss_index = maybe_load_faiss(processed_dir / args.faiss)
    meta = None
    if faiss_index is not None:
        meta_path = processed_dir / args.meta
        if meta_path.exists():
            meta = load_embeddings_meta(meta_path)

    results: List[Tuple[float, Dict[str, Any]]] = []
    if faiss_index is not None and meta:
        qvec = embed_query(args.query, args.model)
        if qvec is not None:
            D, I = faiss_index.search(qvec, args.k)
            ids = meta.get("ids", [])
            for score, idx in zip(D[0], I[0]):
                if idx < 0 or idx >= len(ids):
                    continue
                cid = ids[idx]
                # Find entry by chunk_id
                for e in entries:
                    if e.get("chunk_id") == cid:
                        results.append((float(score), e))
            # Fallback to keyword boosting
    if not results:
        qterms = [t for t in args.query.split() if t.strip()]
        for e in entries:
            score = keyword_score(e, qterms)
            if score > 0:
                results.append((score, e))

    results.sort(key=lambda x: x[0], reverse=True)
    dur = time.time() - start
    print(json.dumps({
        "query": args.query,
        "latency_ms": int(dur * 1000),
        "results": [{
            "score": round(s, 4),
            "chunk_id": r.get("chunk_id"),
            "source_type": r.get("source_type"),
            "content_type": r.get("content_type"),
            "keywords": r.get("keywords", [])[:10],
            "source_file": r.get("source_file"),
        } for s, r in results[:args.k]]
    }, indent=2))


if __name__ == "__main__":
    main()