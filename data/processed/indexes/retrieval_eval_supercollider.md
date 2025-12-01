# Retrieval Evaluation

- Queries: 10
- Model: keyword-only
- Top-k: 10
- Latency (ms): mean=72.44, median=71.51, p95=78.71
- Precision by domain:
  - supercollider: 0.950
- Keyword hit rate by domain:
  - supercollider: 1.000
- Catalog hit rate by domain:
  - supercollider: 0.940

## Sample Queries
- `supercollider in` → domain `supercollider`, latency 81.45 ms, precision@10: 1.000, catalog@10: 1.000
- `supercollider server` → domain `supercollider`, latency 78.71 ms, precision@10: 1.000, catalog@10: 1.000
- `supercollider waitForBoot` → domain `supercollider`, latency 74.87 ms, precision@10: 1.000, catalog@10: 0.900
- `supercollider doWhenBooted` → domain `supercollider`, latency 72.46 ms, precision@10: 1.000, catalog@10: 0.500
- `supercollider SynthDef` → domain `supercollider`, latency 69.35 ms, precision@10: 1.000, catalog@10: 1.000
- `supercollider synthdef` → domain `supercollider`, latency 74.02 ms, precision@10: 1.000, catalog@10: 1.000
- `supercollider in` → domain `supercollider`, latency 68.86 ms, precision@10: 1.000, catalog@10: 1.000
- `supercollider out` → domain `supercollider`, latency 68.75 ms, precision@10: 0.500, catalog@10: 1.000
- `supercollider server` → domain `supercollider`, latency 70.56 ms, precision@10: 1.000, catalog@10: 1.000
- `supercollider Server` → domain `supercollider`, latency 65.35 ms, precision@10: 1.000, catalog@10: 1.000