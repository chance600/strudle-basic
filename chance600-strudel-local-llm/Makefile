.PHONY: serve dataset_strudel train_lora serve_lora llm_proxy

serve:
	python -m http.server 8000

dataset_strudel:
	python scripts/extract_strudel_code.py data/raw/strudel_docs data/models/datasets/strudel_corpus.txt

train_lora:
	python scripts/train_lora.py data/models/base data/models/datasets/strudel_corpus.txt data/models/strudel_lora 800 512

serve_lora:
	python scripts/serve_lora.py data/models/base data/models/strudel_lora 11534

llm_proxy:
	python scripts/llm_proxy.py 11534 http://localhost:11434
