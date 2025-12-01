# Retrieval Evaluation

- Queries: 10
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=17.56, median=7.89, p95=23.59
- Precision by domain:
  - strudel: 1.000
- Keyword hit rate by domain:
  - strudel: 0.680
- Catalog hit rate by domain:
  - strudel: 0.640

## Sample Queries
- `strudel stack` → domain `strudel`, latency 75.08 ms, precision@10: 1.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 9.09 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel stack` → domain `strudel`, latency 7.79 ms, precision@10: 1.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 8.00 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel REPL` → domain `strudel`, latency 23.59 ms, precision@10: 1.000, catalog@10: 0.700
- `strudel samples` → domain `strudel`, latency 7.09 ms, precision@10: 1.000, catalog@10: 0.700
- `strudel slow` → domain `strudel`, latency 6.87 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel read_beatsstack` → domain `strudel`, latency 23.17 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel stack` → domain `strudel`, latency 7.63 ms, precision@10: 1.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 7.30 ms, precision@10: 1.000, catalog@10: 1.000