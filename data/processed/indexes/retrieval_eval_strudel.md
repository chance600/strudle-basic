# Retrieval Evaluation

- Queries: 10
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=76.98, median=25.10, p95=158.57
- Precision by domain:
  - strudel: 0.020
- Keyword hit rate by domain:
  - strudel: 0.020
- Catalog hit rate by domain:
  - strudel: 0.020

## Sample Queries
- `strudel stack` → domain `strudel`, latency 349.54 ms, precision@10: 0.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 56.51 ms, precision@10: 0.000, catalog@10: 0.000
- `strudel stack` → domain `strudel`, latency 16.90 ms, precision@10: 0.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 22.87 ms, precision@10: 0.000, catalog@10: 0.000
- `strudel REPL` → domain `strudel`, latency 158.57 ms, precision@10: 0.000, catalog@10: 0.000
- `strudel samples` → domain `strudel`, latency 19.25 ms, precision@10: 0.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 25.70 ms, precision@10: 0.000, catalog@10: 0.000
- `strudel read_beatsstack` → domain `strudel`, latency 78.17 ms, precision@10: 0.200, catalog@10: 0.200
- `strudel stack` → domain `strudel`, latency 24.50 ms, precision@10: 0.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 17.80 ms, precision@10: 0.000, catalog@10: 0.000