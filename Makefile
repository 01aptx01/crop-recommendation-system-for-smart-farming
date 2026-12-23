PYTHON ?= .venv/bin/python
PIP ?= .venv/bin/pip

.PHONY: install validate train test lint serve docker-up docker-down

install:
	$(PIP) install -r requirements-dev.txt

validate:
	$(PYTHON) scripts/validate_pipeline.py

train:
	$(PYTHON) scripts/train_serving_models.py

test:
	$(PYTHON) -m pytest -v

lint:
	.venv/bin/ruff check app tests scripts/train_serving_models.py scripts/validate_pipeline.py

serve:
	.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down
