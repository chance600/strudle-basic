# Retrieval Evaluation

- Queries: 10
- Model: keyword-only
- Top-k: 10
- Latency (ms): mean=80.16, median=75.14, p95=91.53
- Precision by domain:
  - supercollider: 0.950
- Keyword hit rate by domain:
  - supercollider: 1.000
- Catalog hit rate by domain:
  - supercollider: 0.940

## Sample Queries
- `supercollider in` → domain `supercollider`, latency 115.78 ms, precision@10: 1.000, catalog@10: 1.000
- `supercollider server` → domain `supercollider`, latency 78.06 ms, precision@10: 1.000, catalog@10: 1.000
- `supercollider waitForBoot` → domain `supercollider`, latency 70.34 ms, precision@10: 1.000, catalog@10: 0.900
- `supercollider doWhenBooted` → domain `supercollider`, latency 70.69 ms, precision@10: 1.000, catalog@10: 0.500
- `supercollider SynthDef` → domain `supercollider`, latency 75.26 ms, precision@10: 1.000, catalog@10: 1.000
- `supercollider synthdef` → domain `supercollider`, latency 91.53 ms, precision@10: 1.000, catalog@10: 1.000
- `supercollider in` → domain `supercollider`, latency 73.63 ms, precision@10: 1.000, catalog@10: 1.000
- `supercollider out` → domain `supercollider`, latency 73.48 ms, precision@10: 0.500, catalog@10: 1.000
- `supercollider server` → domain `supercollider`, latency 77.80 ms, precision@10: 1.000, catalog@10: 1.000
- `supercollider Server` → domain `supercollider`, latency 75.03 ms, precision@10: 1.000, catalog@10: 1.000