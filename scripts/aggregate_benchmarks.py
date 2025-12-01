#!/usr/bin/env python3
"""
Aggregate per-domain benchmark metrics across modes and append to docs.

Reads JSON reports produced by evaluate_retrieval.py for each domain and mode,
then writes a summary block to docs/per_domain_faiss_evaluation.md.

No synthetic inputs; all data is derived from existing evaluation artifacts.
"""

import json
from pathlib import Path


DOMAINS = ["hydra", "supercollider", "strudel"]
MODES = [
    ("keyword", "keyword"),
    ("dense_numpy", "dense_numpy"),
    ("dense", "dense_faiss"),
]


def find_report(idx_dir: Path, domain: str, suffix: str) -> Path | None:
    # Preferred naming
    preferred = idx_dir / f"retrieval_eval_{domain}_{suffix}.json"
    if preferred.exists():
        return preferred
    # Fallback naming where domain is duplicated before suffix
    fallback = idx_dir / f"retrieval_eval_{domain}_{domain}_{suffix}.json"
    if fallback.exists():
        return fallback
    return None


def load_metrics(path: Path) -> dict:
    with path.open("r") as f:
        data = json.load(f)
    summary = data.get("summary", {})
    return {
        "num_queries": summary.get("num_queries"),
        "latency_ms": summary.get("latency_ms", {}),
        "precision_by_domain": summary.get("precision_by_domain", {}),
        "keyword_hit_rate": summary.get("keyword_hit_rate"),
        "catalog_hit_rate": summary.get("catalog_hit_rate"),
    }


def format_block(agg: dict[str, dict[str, dict]]) -> str:
    lines = []
    lines.append("\n**Mode Comparison**")
    for domain, modes in agg.items():
        lines.append(f"- {domain.capitalize()}")
        for mode, m in modes.items():
            lat = m.get("latency_ms", {})
            mean = lat.get("mean")
            median = lat.get("median")
            p95 = lat.get("p95")
            prec = m.get("precision_by_domain", {}).get(domain)
            khr = m.get("keyword_hit_rate")
            chr_ = m.get("catalog_hit_rate")
            lines.append(
                f"  - {mode}: precision {prec}, latency mean {mean}ms, median {median}ms, p95 {p95}ms, keyword {khr}, catalog {chr_}"
            )
    lines.append("")
    return "\n".join(lines)


def main():
    idx_dir = Path("data/processed/indexes")
    agg: dict[str, dict[str, dict]] = {}
    for domain in DOMAINS:
        agg[domain] = {}
        for mode, suffix in MODES:
            rp = find_report(idx_dir, domain, suffix)
            if rp:
                agg[domain][mode] = load_metrics(rp)
            else:
                agg[domain][mode] = {"missing": True}

    block = format_block(agg)

    docs_path = Path("docs/per_domain_faiss_evaluation.md")
    content = docs_path.read_text()
    if "**Mode Comparison**" in content:
        # Replace existing block (very simple approach: append anew)
        content += block
    else:
        content += block
    docs_path.write_text(content)
    print("Updated docs/per_domain_faiss_evaluation.md with mode comparison.")


if __name__ == "__main__":
    main()