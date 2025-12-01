# Retrieval Evaluation

- Queries: 10
- Model: keyword-only
- Top-k: 10
- Latency (ms): mean=155.08, median=66.65, p95=68.24
- Precision by domain:
  - hydra: 0.460
- Keyword hit rate by domain:
  - hydra: 1.000
- Catalog hit rate by domain:
  - hydra: 0.540

## Sample Queries
- `hydra osc` → domain `hydra`, latency 954.22 ms, precision@10: 0.200, catalog@10: 0.200
- `hydra rotate` → domain `hydra`, latency 66.98 ms, precision@10: 1.000, catalog@10: 1.000
- `hydra add` → domain `hydra`, latency 68.24 ms, precision@10: 0.000, catalog@10: 0.000
- `hydra diff` → domain `hydra`, latency 66.49 ms, precision@10: 0.800, catalog@10: 0.800
- `hydra out` → domain `hydra`, latency 66.80 ms, precision@10: 0.500, catalog@10: 1.000
- `hydra sin` → domain `hydra`, latency 65.09 ms, precision@10: 0.400, catalog@10: 0.200
- `hydra Mod` → domain `hydra`, latency 65.66 ms, precision@10: 0.600, catalog@10: 0.600
- `hydra mod` → domain `hydra`, latency 65.46 ms, precision@10: 0.600, catalog@10: 0.600
- `hydra add` → domain `hydra`, latency 63.66 ms, precision@10: 0.000, catalog@10: 0.000
- `hydra out` → domain `hydra`, latency 68.21 ms, precision@10: 0.500, catalog@10: 1.000