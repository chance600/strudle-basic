# Retrieval Evaluation

- Queries: 10
- Model: keyword-only
- Top-k: 10
- Latency (ms): mean=213.31, median=68.76, p95=75.35
- Precision by domain:
  - strudel: 0.820
- Keyword hit rate by domain:
  - strudel: 1.000
- Catalog hit rate by domain:
  - strudel: 0.810

## Sample Queries
- `strudel stack` → domain `strudel`, latency 1507.97 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel slow` → domain `strudel`, latency 67.28 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel stack` → domain `strudel`, latency 68.22 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel slow` → domain `strudel`, latency 74.08 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel REPL` → domain `strudel`, latency 69.87 ms, precision@10: 0.000, catalog@10: 0.000
- `strudel samples` → domain `strudel`, latency 66.48 ms, precision@10: 0.200, catalog@10: 0.100
- `strudel slow` → domain `strudel`, latency 68.51 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel read_beatsstack` → domain `strudel`, latency 75.35 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel stack` → domain `strudel`, latency 69.01 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel slow` → domain `strudel`, latency 66.33 ms, precision@10: 1.000, catalog@10: 1.000