# Retrieval Evaluation

- Queries: 10
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=23.05, median=8.77, p95=72.11
- Precision by domain:
  - supercollider: 1.000
- Keyword hit rate by domain:
  - supercollider: 0.390
- Catalog hit rate by domain:
  - supercollider: 0.170

## Sample Queries
- `supercollider in` → domain `supercollider`, latency 72.11 ms, precision@10: 1.000, catalog@10: 0.000
- `supercollider server` → domain `supercollider`, latency 8.29 ms, precision@10: 1.000, catalog@10: 0.200
- `supercollider waitForBoot` → domain `supercollider`, latency 25.50 ms, precision@10: 1.000, catalog@10: 0.200
- `supercollider doWhenBooted` → domain `supercollider`, latency 73.79 ms, precision@10: 1.000, catalog@10: 0.000
- `supercollider SynthDef` → domain `supercollider`, latency 9.04 ms, precision@10: 1.000, catalog@10: 0.400
- `supercollider synthdef` → domain `supercollider`, latency 9.21 ms, precision@10: 1.000, catalog@10: 0.400
- `supercollider in` → domain `supercollider`, latency 8.49 ms, precision@10: 1.000, catalog@10: 0.000
- `supercollider out` → domain `supercollider`, latency 8.14 ms, precision@10: 1.000, catalog@10: 0.100
- `supercollider server` → domain `supercollider`, latency 7.98 ms, precision@10: 1.000, catalog@10: 0.200
- `supercollider Server` → domain `supercollider`, latency 7.90 ms, precision@10: 1.000, catalog@10: 0.200