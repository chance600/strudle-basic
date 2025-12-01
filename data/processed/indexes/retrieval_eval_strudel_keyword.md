# Retrieval Evaluation

- Queries: 10
- Model: keyword-only
- Top-k: 10
- Latency (ms): mean=79.90, median=74.64, p95=96.51
- Precision by domain:
  - strudel: 0.820
- Keyword hit rate by domain:
  - strudel: 1.000
- Catalog hit rate by domain:
  - strudel: 0.810

## Sample Queries
- `strudel stack` → domain `strudel`, latency 115.13 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel slow` → domain `strudel`, latency 73.35 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel stack` → domain `strudel`, latency 72.04 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel slow` → domain `strudel`, latency 74.53 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel REPL` → domain `strudel`, latency 74.76 ms, precision@10: 0.000, catalog@10: 0.000
- `strudel samples` → domain `strudel`, latency 96.51 ms, precision@10: 0.200, catalog@10: 0.100
- `strudel slow` → domain `strudel`, latency 71.65 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel read_beatsstack` → domain `strudel`, latency 70.90 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel stack` → domain `strudel`, latency 75.08 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel slow` → domain `strudel`, latency 75.09 ms, precision@10: 1.000, catalog@10: 1.000