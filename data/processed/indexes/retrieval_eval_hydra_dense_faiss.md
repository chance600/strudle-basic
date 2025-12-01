# Retrieval Evaluation

- Queries: 10
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=16.29, median=8.01, p95=23.55
- Precision by domain:
  - hydra: 1.000
- Keyword hit rate by domain:
  - hydra: 0.020
- Catalog hit rate by domain:
  - hydra: 0.000

## Sample Queries
- `hydra osc` → domain `hydra`, latency 77.23 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra rotate` → domain `hydra`, latency 23.55 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra add` → domain `hydra`, latency 8.04 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra diff` → domain `hydra`, latency 7.98 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra out` → domain `hydra`, latency 7.36 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra sin` → domain `hydra`, latency 6.95 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra Mod` → domain `hydra`, latency 7.44 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra mod` → domain `hydra`, latency 7.74 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra add` → domain `hydra`, latency 8.27 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra out` → domain `hydra`, latency 8.31 ms, precision@10: 1.000, catalog@10: 0.000