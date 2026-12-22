PYTHON ?= python

.PHONY: setup
setup:
	$(PYTHON) -m pip install -r requirements-ingest.txt

.PHONY: ingest embed eval serve
ingest:
	$(PYTHON) -m src.ingest.pipeline
embed:
	$(PYTHON) -m src.ingest.embed
eval:
	$(PYTHON) eval/run_eval.py
serve:
	uvicorn src.api.main:app --host 127.0.0.1 --port 8000
