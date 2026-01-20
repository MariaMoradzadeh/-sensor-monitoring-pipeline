.PHONY: help up down psql schema venv install gen load alerts kpi fmt lint precommit-install precommit check

help:
	@echo "Commands:"
	@echo "  make up              Start PostgreSQL"
	@echo "  make down            Stop PostgreSQL"
	@echo "  make psql            Open psql shell"
	@echo "  make schema          Apply DB schema"
	@echo "  make venv            Create venv"
	@echo "  make install         Install dependencies"
	@echo "  make gen             Generate sample sensor JSON"
	@echo "  make load            Load latest generated JSON into DB"
	@echo "  make alerts          Detect alerts (rule-based)"
	@echo "  make kpi             Run analytics SQL"
	@echo "  make fmt             Format code (ruff)"
	@echo "  make lint            Lint code (ruff)"
	@echo "  make precommit       Run pre-commit on all files"
	@echo "  make check           Run lint + format check + pre-commit"

up:
	docker compose up -d

down:
	docker compose down

psql:
	docker compose exec db psql -U etl -d etldb

schema:
	docker compose exec -T db psql -U etl -d etldb < sql/schema.sql

venv:
	python3 -m venv .venv

install:
	. .venv/bin/activate && python -m pip install --upgrade pip && pip install -r requirements.txt && pip install ruff pre-commit

gen:
	. .venv/bin/activate && python src/generate_data.py

load:
	. .venv/bin/activate && JSON_PATH=$$(ls -t data/raw/*.json | head -n 1) && DB_PORT=5433 python src/load_readings.py "$$JSON_PATH"

alerts:
	. .venv/bin/activate && DB_PORT=5433 python src/detect_alerts.py

kpi:
	docker compose exec -T db psql -U etl -d etldb < sql/analytics.sql

fmt:
	. .venv/bin/activate && ruff format .

lint:
	. .venv/bin/activate && ruff check .

precommit-install:
	. .venv/bin/activate && pip install -q pre-commit ruff && pre-commit install

precommit:
	. .venv/bin/activate && pip install -q pre-commit ruff && pre-commit run --all-files

check:
	$(MAKE) lint
	. .venv/bin/activate && ruff format --check .
	$(MAKE) precommit
