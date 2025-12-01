# Retrieval Evaluation

- Queries: 10
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=59.17, median=9.55, p95=131.29
- Precision by domain:
  - strudel: 1.000
- Keyword hit rate by domain:
  - strudel: 0.680
- Catalog hit rate by domain:
  - strudel: 0.640

## Sample Queries
- `strudel stack` → domain `strudel`, latency 131.29 ms, precision@10: 1.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 9.45 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel stack` → domain `strudel`, latency 8.93 ms, precision@10: 1.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 8.22 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel REPL` → domain `strudel`, latency 365.56 ms, precision@10: 1.000, catalog@10: 0.700
- `strudel samples` → domain `strudel`, latency 16.28 ms, precision@10: 1.000, catalog@10: 0.700
- `strudel slow` → domain `strudel`, latency 9.27 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel read_beatsstack` → domain `strudel`, latency 24.66 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel stack` → domain `strudel`, latency 9.64 ms, precision@10: 1.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 8.35 ms, precision@10: 1.000, catalog@10: 1.000