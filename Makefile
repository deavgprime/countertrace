.PHONY: hygiene lint format-check typecheck test check

hygiene:
	python3 scripts/check_hygiene.py

lint:
	uv run ruff check src tests scripts

format-check:
	uv run ruff format --check src tests scripts

typecheck:
	uv run mypy src tests

test:
	uv run pytest --cov=countertrace --cov-report=term-missing -m "not docker"

check: hygiene lint format-check typecheck test
