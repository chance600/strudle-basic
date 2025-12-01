# Retrieval Evaluation

- Queries: 10
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=24.81, median=7.96, p95=26.55
- Precision by domain:
  - hydra: 1.000
- Keyword hit rate by domain:
  - hydra: 0.020
- Catalog hit rate by domain:
  - hydra: 0.000

## Sample Queries
- `hydra osc` → domain `hydra`, latency 160.22 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra rotate` → domain `hydra`, latency 26.55 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra add` → domain `hydra`, latency 8.10 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra diff` → domain `hydra`, latency 8.04 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra out` → domain `hydra`, latency 7.37 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra sin` → domain `hydra`, latency 7.87 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra Mod` → domain `hydra`, latency 8.09 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra mod` → domain `hydra`, latency 7.01 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra add` → domain `hydra`, latency 7.55 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra out` → domain `hydra`, latency 7.24 ms, precision@10: 1.000, catalog@10: 0.000