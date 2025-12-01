# Retrieval Evaluation

- Queries: 10
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=19.15, median=9.11, p95=26.70
- Precision by domain:
  - strudel: 1.000
- Keyword hit rate by domain:
  - strudel: 0.680
- Catalog hit rate by domain:
  - strudel: 0.640

## Sample Queries
- `strudel stack` → domain `strudel`, latency 76.93 ms, precision@10: 1.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 9.48 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel stack` → domain `strudel`, latency 9.26 ms, precision@10: 1.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 8.95 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel REPL` → domain `strudel`, latency 26.70 ms, precision@10: 1.000, catalog@10: 0.700
- `strudel samples` → domain `strudel`, latency 8.87 ms, precision@10: 1.000, catalog@10: 0.700
- `strudel slow` → domain `strudel`, latency 8.45 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel read_beatsstack` → domain `strudel`, latency 26.61 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel stack` → domain `strudel`, latency 8.05 ms, precision@10: 1.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 8.23 ms, precision@10: 1.000, catalog@10: 1.000