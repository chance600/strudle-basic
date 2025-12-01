#!/usr/bin/env python3
"""
Run retrieval evaluations across domains and modes with explicit output suffixes.

This script shells out to scripts/evaluate_retrieval.py to avoid importing internals.
It ensures outputs use consistent suffixes: keyword, dense_numpy, dense_faiss.

Usage:
  python scripts/run_benchmarks.py --processed-dir data/processed --top-k 10

Notes:
  - Requires per-domain embeddings for dense_numpy and per-domain FAISS/meta for dense.
  - No synthetic inputs; uses existing artifacts under data/processed/indexes.
"""

import argparse
import subprocess
import sys
from pathlib import Path


DOMAINS = ["hydra", "supercollider", "strudel"]


def run(cmd: list[str]) -> None:
    print("$", " ".join(cmd))
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(res.stdout)
    if res.returncode != 0:
        print(f"Command failed: {res.returncode}")
        sys.exit(res.returncode)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--processed-dir", default="data/processed")
    ap.add_argument("--top-k", default=10, type=int)
    ap.add_argument("--venv-python", default="./.venv/bin/python")
    args = ap.parse_args()

    processed_dir = args.processed_dir
    idx_dir = Path(processed_dir) / "indexes"

    for domain in DOMAINS:
        # Keyword mode
        run([
            args.venv_python,
            "scripts/evaluate_retrieval.py",
            "--processed-dir", processed_dir,
            "--mode", "keyword",
            "--domain", domain,
            "--top-k", str(args.top_k),
            "--out-suffix", "keyword",
        ])

        # Dense-numpy mode (requires domain embeddings)
        emb_npy = idx_dir / f"embeddings_{domain}.npy"
        emb_meta = idx_dir / f"embeddings_meta_{domain}.json"
        if emb_npy.exists() and emb_meta.exists():
            run([
                args.venv_python,
                "scripts/evaluate_retrieval.py",
                "--processed-dir", processed_dir,
                "--mode", "dense_numpy",
                "--domain", domain,
                "--top-k", str(args.top_k),
                "--emb-npy", str(emb_npy),
                "--emb-meta", str(emb_meta),
                "--out-suffix", "dense_numpy",
            ])
        else:
            print(f"[skip] dense_numpy for {domain}: missing embeddings/meta")

        # Dense FAISS mode (requires per-domain FAISS + meta)
        faiss_index = idx_dir / f"faiss_{domain}.index"
        if faiss_index.exists() and emb_meta.exists():
            run([
                args.venv_python,
                "scripts/evaluate_retrieval.py",
                "--processed-dir", processed_dir,
                "--mode", "dense",
                "--domain", domain,
                "--top-k", str(args.top_k),
                "--faiss-index", str(faiss_index),
                "--emb-meta", str(emb_meta),
                "--out-suffix", "dense_faiss",
            ])
        else:
            print(f"[skip] dense (FAISS) for {domain}: missing faiss index or meta")


if __name__ == "__main__":
    main()