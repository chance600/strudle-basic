# Retrieval Evaluation

- Queries: 10
- Model: keyword-only
- Top-k: 10
- Latency (ms): mean=189.50, median=75.00, p95=80.37
- Precision by domain:
  - hydra: 0.460
- Keyword hit rate by domain:
  - hydra: 1.000
- Catalog hit rate by domain:
  - hydra: 0.540

## Sample Queries
- `hydra osc` → domain `hydra`, latency 1217.81 ms, precision@10: 0.200, catalog@10: 0.200
- `hydra rotate` → domain `hydra`, latency 78.81 ms, precision@10: 1.000, catalog@10: 1.000
- `hydra add` → domain `hydra`, latency 80.37 ms, precision@10: 0.000, catalog@10: 0.000
- `hydra diff` → domain `hydra`, latency 79.72 ms, precision@10: 0.800, catalog@10: 0.800
- `hydra out` → domain `hydra`, latency 75.23 ms, precision@10: 0.500, catalog@10: 1.000
- `hydra sin` → domain `hydra`, latency 71.43 ms, precision@10: 0.400, catalog@10: 0.200
- `hydra Mod` → domain `hydra`, latency 74.77 ms, precision@10: 0.600, catalog@10: 0.600
- `hydra mod` → domain `hydra`, latency 71.18 ms, precision@10: 0.600, catalog@10: 0.600
- `hydra add` → domain `hydra`, latency 72.60 ms, precision@10: 0.000, catalog@10: 0.000
- `hydra out` → domain `hydra`, latency 73.06 ms, precision@10: 0.500, catalog@10: 1.000