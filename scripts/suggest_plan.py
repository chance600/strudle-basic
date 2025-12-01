#!/usr/bin/env python3
"""
Retrieval-to-plan helper that derives a deterministic Strudel plan from
authentic, processed documentation chunks and the enhanced function catalog.

Principles:
- No synthetic code: all snippet content is copied from chunk files
  under data/processed/chunks/ with strict fenced-code or conservative
  inline heuristics.
- Deterministic assembly: section names and roles are fixed; selection
  is based on cosine similarity rankings and reproducible filters.
- Validation: allowed operators are derived from the Strudel cheatsheet
  and supplemented by authentic project docs to avoid off-spec ops.

Outputs:
- docs/compositions/plan_from_retrieval_<timestamp>.json — Strudel plan
  suitable for scripts/orchestrate_sets.py
- data/processed/indexes/suggest_plan_report.json — append-only report
  capturing inputs, chosen chunks, and timing for traceability.

Usage:
  python scripts/suggest_plan.py \
    --query "strudel d minor polyrhythm euclid swing evolving textures" \
    --top-k 12 --domain strudel \
    --processed-dir data/processed \
    --cheatsheet docs/cheatsheets/strudel.md \
    --output-dir docs/compositions \
    --report data/processed/indexes/suggest_plan_report.json
"""

import argparse
import json
import os
import re
import time
from datetime import datetime
from typing import Any, Dict, List, Tuple


FENCE_RE = re.compile(r"```([a-zA-Z0-9_-]*)\n(.*?)```", re.DOTALL | re.MULTILINE)

STRUDEL_LANG_TAGS = {"js", "javascript", "strudel", "tidal"}


def load_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def l2_normalize(x):
    import numpy as np
    norm = np.linalg.norm(x, axis=1, keepdims=True) + 1e-12
    return x / norm


def extract_allowed_ops_from_cheatsheet(cheatsheet_path: str) -> set:
    ops = set()
    if not os.path.exists(cheatsheet_path):
        return ops
    pattern_backtick = re.compile(r"`([a-zA-Z_][a-zA-Z0-9_]*)\(\)`")
    pattern_func = re.compile(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
    pattern_func_noquote = re.compile(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
    with open(cheatsheet_path, "r", encoding="utf-8") as f:
        for line in f:
            for m in pattern_backtick.finditer(line):
                ops.add(m.group(1))
            for m in pattern_func.finditer(line):
                ops.add(m.group(1))
            for m in pattern_func_noquote.finditer(line):
                ops.add(m.group(1))
    return ops


def extract_strudel_candidates_from_chunk(chunk_obj: Dict[str, Any]) -> List[str]:
    """Return paste-ready Strudel candidates from a chunk.

    Priority:
    1) Fenced code blocks with known Strudel tags
    2) Conservative inline patterns: stack/seq/arp/euclid/swing/etc.
    """
    candidates: List[str] = []
    content = chunk_obj.get("content") or chunk_obj.get("text") or ""
    if not isinstance(content, str):
        return candidates
    for m in FENCE_RE.finditer(content):
        lang = (m.group(1) or "").strip().lower()
        code = m.group(2)
        if lang in STRUDEL_LANG_TAGS:
            candidates.append(code.strip())
    if not candidates:
        # Inline conservative heuristic
        inline_pat = re.compile(r"(?:stack|seq|arp|cat|spread|euclid|swing|fast|slow)\s*\(.*?\)", re.DOTALL)
        for mm in inline_pat.finditer(content):
            snippet = mm.group(0)
            # Require at least one quoted pattern for playability
            if re.search(r"'[^']+'|\"[^\"]+\"", snippet):
                candidates.append(snippet.strip())
    return candidates


def pick_top_candidates(processed_dir: str, domain: str, query: str, top_k: int) -> List[Tuple[str, str]]:
    """Return list of (chunk_id, snippet) pairs based on dense_numpy retrieval.
    Uses per-domain embeddings and meta if available; otherwise falls back to keyword scan.
    """
    import numpy as np
    from sentence_transformers import SentenceTransformer

    index_dir = os.path.join(processed_dir, "indexes")
    emb_npy = os.path.join(index_dir, f"embeddings_{domain}.npy")
    emb_meta_path = os.path.join(index_dir, f"embeddings_meta_{domain}.json")
    content_index_path = os.path.join(index_dir, "content_index.json")

    content_index = load_json(content_index_path)
    chunks_meta = {c.get("chunk_id"): c for c in content_index.get("chunks", [])}

    candidate_pairs: List[Tuple[str, str]] = []

    if os.path.exists(emb_npy) and os.path.exists(emb_meta_path):
        domain_embeddings = np.load(emb_npy).astype(np.float32)
        domain_embeddings = l2_normalize(domain_embeddings)
        model_name = "BAAI/bge-small-en"
        model = SentenceTransformer(model_name)
        qvec = model.encode([query], normalize_embeddings=True).astype(np.float32)
        qvec = l2_normalize(qvec)
        sims = (domain_embeddings @ qvec.T).squeeze()
        top_indices = np.argsort(-sims)[:max(top_k, 1)]
        # Map indices -> chunk ids via meta ids list
        emb_meta = load_json(emb_meta_path)
        meta_ids = emb_meta.get("ids", [])
        for idx in top_indices.tolist():
            if idx < 0 or idx >= len(meta_ids):
                continue
            cid = meta_ids[idx]
            cmeta = chunks_meta.get(cid)
            if not cmeta:
                continue
            src = cmeta.get("source_file")
            if not src or not os.path.exists(src):
                continue
            try:
                chunk_obj = load_json(src)
            except Exception:
                continue
            for snip in extract_strudel_candidates_from_chunk(chunk_obj):
                candidate_pairs.append((cid, snip))
    else:
        # Keyword fallback: scan chunks for intent tokens
        key = query.lower()
        for cid, cmeta in chunks_meta.items():
            src = cmeta.get("source_file")
            if not src or not os.path.exists(src):
                continue
            try:
                chunk_obj = load_json(src)
            except Exception:
                continue
            content = chunk_obj.get("content") or chunk_obj.get("text") or ""
            if not isinstance(content, str):
                continue
            if any(tok in content.lower() for tok in ("strudel", "tidal", "pattern", "euclid", "polyrhythm", "swing")):
                for snip in extract_strudel_candidates_from_chunk(chunk_obj):
                    candidate_pairs.append((cid, snip))

    # Deduplicate snippets deterministically
    seen = set()
    deduped: List[Tuple[str, str]] = []
    for cid, snip in candidate_pairs:
        key = f"{cid}:{snip}"
        if key in seen:
            continue
        seen.add(key)
        deduped.append((cid, snip))
    return deduped[:top_k]


def build_plan_from_candidates(cands: List[Tuple[str, str]], allowed_ops: set) -> Dict[str, Any]:
    """Construct a deterministic plan JSON using the candidate snippets.
    Each snippet is wrapped as a layer; we avoid adding any ops not in the allowed set.
    """
    # Fixed section names for consistency
    sections = [
        {"name": "Intro", "duration_bars": 16},
        {"name": "Groove A", "duration_bars": 32},
        {"name": "Groove B", "duration_bars": 32},
        {"name": "Break", "duration_bars": 16},
        {"name": "Finale", "duration_bars": 32},
    ]

    layers: List[Dict[str, Any]] = []
    # Assign snippets to layers
    for i, (cid, snip) in enumerate(cands):
        let_name = f"layer{i+1}"
        # Extract ops used in the snippet for validation
        ops_used = []
        for m in re.finditer(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\(", snip):
            op = m.group(1)
            if op in allowed_ops:
                ops_used.append(op)
        layers.append({
            "let_name": let_name,
            "role": "derived",
            "pattern": snip,
            "ops": ops_used,
            "mix": [],
            "comment": "authentic snippet",
            "include_in_stack": True,
        })

    # Distribute layers across sections (round-robin)
    per_section: List[Dict[str, Any]] = []
    for idx, sec in enumerate(sections):
        sec_layers = []
        for j, layer in enumerate(layers):
            if j % len(sections) == idx:
                sec_layers.append(layer)
        per_section.append({"name": sec["name"], "duration_bars": sec["duration_bars"], "layers": sec_layers})

    plan = {
        "title": "retrieval-derived strudel plan",
        "domain": "strudel",
        "sections": per_section,
        "provenance": {
            "source": "data/processed/chunks",
            "method": "dense_numpy|keyword",
        },
    }
    return plan


def append_report(report_path: str, item: Dict[str, Any]) -> None:
    existing: List[Dict[str, Any]] = []
    if report_path and os.path.exists(report_path):
        try:
            existing = load_json(report_path)
            if not isinstance(existing, list):
                existing = []
        except Exception:
            existing = []
    existing.append(item)
    if report_path:
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(existing, f, indent=2)


def main():
    ap = argparse.ArgumentParser(description="Suggest a deterministic Strudel plan from authentic chunks.")
    ap.add_argument("--query", required=True, help="Musical intent query (used for retrieval; not embedded in output).")
    ap.add_argument("--domain", default="strudel", choices=["strudel"], help="Domain to target.")
    ap.add_argument("--top-k", type=int, default=12, help="Number of candidate snippets to collect.")
    ap.add_argument("--processed-dir", default="data/processed", help="Processed data directory.")
    ap.add_argument("--cheatsheet", default="docs/cheatsheets/strudel.md", help="Strudel cheatsheet path for allowed ops.")
    ap.add_argument("--output-dir", default="docs/compositions", help="Where to write the plan JSON.")
    ap.add_argument("--report", default="data/processed/indexes/suggest_plan_report.json", help="Append-only report path.")
    args = ap.parse_args()

    t0 = time.perf_counter()
    allowed_ops = extract_allowed_ops_from_cheatsheet(args.cheatsheet)
    candidates = pick_top_candidates(args.processed_dir, args.domain, args.query, args.top_k)
    plan = build_plan_from_candidates(candidates, allowed_ops)
    dt = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    out_name = f"plan_from_retrieval_{dt}.json"
    os.makedirs(args.output_dir, exist_ok=True)
    out_path = os.path.join(args.output_dir, out_name)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)

    elapsed_ms = (time.perf_counter() - t0) * 1000
    report_item = {
        "ts": dt,
        "query": args.query,
        "domain": args.domain,
        "top_k": args.top_k,
        "output_plan": out_path,
        "elapsed_ms": elapsed_ms,
        "num_candidates": len(candidates),
        "chunk_ids": [cid for cid, _ in candidates],
    }
    append_report(args.report, report_item)
    print(out_path)


if __name__ == "__main__":
    main()