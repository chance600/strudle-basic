# Retrieval Evaluation

- Queries: 10
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=25.23, median=9.16, p95=78.50
- Precision by domain:
  - supercollider: 1.000
- Keyword hit rate by domain:
  - supercollider: 0.390
- Catalog hit rate by domain:
  - supercollider: 0.170

## Sample Queries
- `supercollider in` → domain `supercollider`, latency 78.50 ms, precision@10: 1.000, catalog@10: 0.000
- `supercollider server` → domain `supercollider`, latency 9.07 ms, precision@10: 1.000, catalog@10: 0.200
- `supercollider waitForBoot` → domain `supercollider`, latency 85.82 ms, precision@10: 1.000, catalog@10: 0.200
- `supercollider doWhenBooted` → domain `supercollider`, latency 26.85 ms, precision@10: 1.000, catalog@10: 0.000
- `supercollider SynthDef` → domain `supercollider`, latency 9.24 ms, precision@10: 1.000, catalog@10: 0.400
- `supercollider synthdef` → domain `supercollider`, latency 9.54 ms, precision@10: 1.000, catalog@10: 0.400
- `supercollider in` → domain `supercollider`, latency 7.90 ms, precision@10: 1.000, catalog@10: 0.000
- `supercollider out` → domain `supercollider`, latency 8.93 ms, precision@10: 1.000, catalog@10: 0.100
- `supercollider server` → domain `supercollider`, latency 8.28 ms, precision@10: 1.000, catalog@10: 0.200
- `supercollider Server` → domain `supercollider`, latency 8.20 ms, precision@10: 1.000, catalog@10: 0.200