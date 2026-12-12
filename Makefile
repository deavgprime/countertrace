GO ?= go

.PHONY: hygiene lint format-check typecheck test build-probe test-probe verify-controls reproduce-tables check

hygiene:
	python3 scripts/check_hygiene.py

lint:
	uv run ruff check src tests scripts

format-check:
	uv run ruff format --check src tests scripts

typecheck:
	uv run mypy src tests

build-probe:
	mkdir -p dist
	cd probe && CGO_ENABLED=0 $(GO) build -trimpath -buildvcs=false -o ../dist/countertrace-probe ./cmd/countertrace-probe

test-probe:
	cd probe && $(GO) vet ./... && $(GO) test -race ./...

test:
	uv run pytest --cov=countertrace --cov-report=term-missing -m "not docker"

check: hygiene lint format-check typecheck test

verify-controls:
	uv run python scripts/verify_gold_controls.py --mode docker

reproduce-tables:
	uv run python scripts/reproduce_paper_artifacts.py
	uv run python scripts/analyze_v1_results.py --dataset results/v1.0.0/scored_dataset.json --out-dir results/v1.0.0 --no-figures
	uv run python scripts/verify_report_numbers.py --metrics results/v1.0.0/metrics.json --report docs/report.md

security:
	uv run bandit -c pyproject.toml -r src -q
