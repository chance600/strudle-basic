# Retrieval Evaluation

- Queries: 10
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=32.82, median=14.37, p95=54.38
- Precision by domain:
  - hydra: 1.000
- Keyword hit rate by domain:
  - hydra: 0.030
- Catalog hit rate by domain:
  - hydra: 0.000

## Sample Queries
- `hydra osc` → domain `hydra`, latency 142.87 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra out` → domain `hydra`, latency 39.00 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra rotate` → domain `hydra`, latency 12.77 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra after` → domain `hydra`, latency 14.78 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra osc` → domain `hydra`, latency 11.14 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra rotate` → domain `hydra`, latency 11.23 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra add` → domain `hydra`, latency 13.96 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra diff` → domain `hydra`, latency 54.38 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra out` → domain `hydra`, latency 11.89 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra out` → domain `hydra`, latency 16.22 ms, precision@10: 1.000, catalog@10: 0.000