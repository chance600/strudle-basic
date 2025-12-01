# Retrieval Evaluation

- Queries: 16
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=15.80, median=8.19, p95=24.23
- Precision by domain:
  - supercollider: 1.000
  - hydra: 1.000
- Keyword hit rate by domain:
  - supercollider: 0.388
  - hydra: 0.013
- Catalog hit rate by domain:
  - supercollider: 0.163
  - hydra: 0.000

## Sample Queries
- `supercollider in` → domain `supercollider`, latency 77.63 ms, precision@10: 1.000, catalog@10: 0.000
- `supercollider server` → domain `supercollider`, latency 8.48 ms, precision@10: 1.000, catalog@10: 0.200
- `supercollider waitForBoot` → domain `supercollider`, latency 24.23 ms, precision@10: 1.000, catalog@10: 0.200
- `supercollider doWhenBooted` → domain `supercollider`, latency 22.83 ms, precision@10: 1.000, catalog@10: 0.000
- `supercollider SynthDef` → domain `supercollider`, latency 7.29 ms, precision@10: 1.000, catalog@10: 0.400
- `supercollider synthdef` → domain `supercollider`, latency 6.82 ms, precision@10: 1.000, catalog@10: 0.400
- `supercollider in` → domain `supercollider`, latency 6.62 ms, precision@10: 1.000, catalog@10: 0.000
- `supercollider out` → domain `supercollider`, latency 7.31 ms, precision@10: 1.000, catalog@10: 0.100
- `hydra osc` → domain `hydra`, latency 21.75 ms, precision@10: 1.000, catalog@10: 0.000
- `hydra rotate` → domain `hydra`, latency 21.99 ms, precision@10: 1.000, catalog@10: 0.000