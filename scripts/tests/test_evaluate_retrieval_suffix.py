#!/usr/bin/env python3
"""
Lightweight test for evaluate_retrieval.py output path suffix handling.

Verifies that combinations of domain and out-suffix produce the expected filenames
without overwriting the base retrieval_eval.* outputs.
"""

import importlib.util
import types

# Load evaluate_retrieval.py as a module from file path
spec = importlib.util.spec_from_file_location(
    "evaluate_retrieval", "scripts/evaluate_retrieval.py"
)
eval_mod = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(eval_mod)


def mk_args(processed_dir="data/processed", domain=None, out_suffix=None):
    args = types.SimpleNamespace()
    args.processed_dir = processed_dir
    args.domain = domain
    args.out_suffix = out_suffix
    return args


def assert_paths(domain, suffix, expected_json, expected_md):
    json_path, md_path = eval_mod.compute_output_paths(
        processed_dir="data/processed", domain=domain, out_suffix=suffix
    )
    assert json_path == expected_json, f"json path mismatch: {json_path} != {expected_json}"
    assert md_path == expected_md, f"md path mismatch: {md_path} != {expected_md}"


def run():
    # No domain, no suffix
    assert_paths(None, None,
                 "data/processed/indexes/retrieval_eval.json",
                 "data/processed/indexes/retrieval_eval.md")

    # Domain only
    assert_paths("hydra", None,
                 "data/processed/indexes/retrieval_eval_hydra.json",
                 "data/processed/indexes/retrieval_eval_hydra.md")

    # Suffix only
    assert_paths(None, "keyword",
                 "data/processed/indexes/retrieval_eval_keyword.json",
                 "data/processed/indexes/retrieval_eval_keyword.md")

    # Domain + suffix
    assert_paths("supercollider", "dense_numpy",
                 "data/processed/indexes/retrieval_eval_supercollider_dense_numpy.json",
                 "data/processed/indexes/retrieval_eval_supercollider_dense_numpy.md")

    print("All out-suffix path tests passed.")


if __name__ == "__main__":
    run()