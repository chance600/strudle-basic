# Retrieval Evaluation

- Queries: 10
- Model: keyword-only
- Top-k: 10
- Latency (ms): mean=154.83, median=74.55, p95=76.65
- Precision by domain:
  - hydra: 0.470
- Keyword hit rate by domain:
  - hydra: 1.000
- Catalog hit rate by domain:
  - hydra: 0.670

## Sample Queries
- `hydra osc` → domain `hydra`, latency 888.09 ms, precision@10: 0.200, catalog@10: 0.200
- `hydra out` → domain `hydra`, latency 74.49 ms, precision@10: 0.500, catalog@10: 1.000
- `hydra rotate` → domain `hydra`, latency 69.89 ms, precision@10: 1.000, catalog@10: 1.000
- `hydra after` → domain `hydra`, latency 74.62 ms, precision@10: 0.000, catalog@10: 0.500
- `hydra osc` → domain `hydra`, latency 74.88 ms, precision@10: 0.200, catalog@10: 0.200
- `hydra rotate` → domain `hydra`, latency 73.07 ms, precision@10: 1.000, catalog@10: 1.000
- `hydra add` → domain `hydra`, latency 72.95 ms, precision@10: 0.000, catalog@10: 0.000
- `hydra diff` → domain `hydra`, latency 76.65 ms, precision@10: 0.800, catalog@10: 0.800
- `hydra out` → domain `hydra`, latency 67.34 ms, precision@10: 0.500, catalog@10: 1.000
- `hydra out` → domain `hydra`, latency 76.30 ms, precision@10: 0.500, catalog@10: 1.000