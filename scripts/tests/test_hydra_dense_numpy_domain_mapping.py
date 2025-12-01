#!/usr/bin/env python3
"""
Test that dense_numpy Hydra evaluation labels results with the correct domain.

Asserts that top-k results for Hydra queries have `source_type == 'hydra'`
and that the summary domain precision is 1.0.
"""

import importlib.util


# Load evaluate_retrieval.py as a module from file path
spec = importlib.util.spec_from_file_location(
    "evaluate_retrieval", "scripts/evaluate_retrieval.py"
)
eval_mod = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(eval_mod)


def test_hydra_dense_numpy_domain_mapping():
    report = eval_mod.evaluate(
        processed_dir="data/processed",
        model_name="BAAI/bge-small-en",
        per_domain_queries=2,
        top_k=5,
        emb_meta_path="data/processed/indexes/embeddings_meta_hydra.json",
        emb_npy_path="data/processed/indexes/embeddings_hydra.npy",
        domain_filter="hydra",
        mode="dense_numpy",
        fallback="none",
    )

    # All results should be labeled as hydra for the dense-numpy per-domain slice
    for q in report.get("queries", []):
        for r in q.get("results", []):
            assert r.get("source_type") == "hydra"

    # Summary precision by domain should be 1.0 for hydra
    summary = report.get("summary", {})
    precision_by_domain = summary.get("precision_by_domain", {})
    assert precision_by_domain.get("hydra") == 1.0