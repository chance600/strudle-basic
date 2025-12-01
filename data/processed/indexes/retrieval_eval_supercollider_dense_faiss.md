# Retrieval Evaluation

- Queries: 10
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=18.37, median=8.61, p95=23.69
- Precision by domain:
  - supercollider: 1.000
- Keyword hit rate by domain:
  - supercollider: 0.390
- Catalog hit rate by domain:
  - supercollider: 0.170

## Sample Queries
- `supercollider in` → domain `supercollider`, latency 77.51 ms, precision@10: 1.000, catalog@10: 0.000
- `supercollider server` → domain `supercollider`, latency 8.14 ms, precision@10: 1.000, catalog@10: 0.200
- `supercollider waitForBoot` → domain `supercollider`, latency 23.62 ms, precision@10: 1.000, catalog@10: 0.200
- `supercollider doWhenBooted` → domain `supercollider`, latency 23.69 ms, precision@10: 1.000, catalog@10: 0.000
- `supercollider SynthDef` → domain `supercollider`, latency 9.29 ms, precision@10: 1.000, catalog@10: 0.400
- `supercollider synthdef` → domain `supercollider`, latency 8.73 ms, precision@10: 1.000, catalog@10: 0.400
- `supercollider in` → domain `supercollider`, latency 7.96 ms, precision@10: 1.000, catalog@10: 0.000
- `supercollider out` → domain `supercollider`, latency 8.20 ms, precision@10: 1.000, catalog@10: 0.100
- `supercollider server` → domain `supercollider`, latency 8.50 ms, precision@10: 1.000, catalog@10: 0.200
- `supercollider Server` → domain `supercollider`, latency 8.09 ms, precision@10: 1.000, catalog@10: 0.200