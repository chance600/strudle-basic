# Retrieval Evaluation

- Queries: 10
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=20.06, median=8.14, p95=25.83
- Precision by domain:
  - hydra: 1.000
- Keyword hit rate by domain:
  - hydra: 0.020
- Catalog hit rate by domain:
  - hydra: 0.000

## Sample Queries
- `hydra osc` → domain `hydra`, latency 110.24 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra rotate` → domain `hydra`, latency 25.83 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra add` → domain `hydra`, latency 8.22 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra diff` → domain `hydra`, latency 8.62 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra out` → domain `hydra`, latency 7.87 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra sin` → domain `hydra`, latency 8.05 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra Mod` → domain `hydra`, latency 7.73 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra mod` → domain `hydra`, latency 7.68 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra add` → domain `hydra`, latency 8.31 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra out` → domain `hydra`, latency 8.06 ms, precision@10: 1.000, catalog@10: 0.000