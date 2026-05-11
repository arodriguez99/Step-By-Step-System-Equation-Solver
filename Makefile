.PHONY: format check type-check test clean run-cmd run-pdf generate-snapshots all

format:
	ruff format .

check:
	ruff check .

type-check:
	uvx ty check ./src/

test:
	uv run -m pytest tests/ -v

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .ruff_cache

run-cmd:
	uv run -m src.main --output cmd

run-pdf:
	uv run -m src.main --output pdf

generate-snapshots:
	uv run -m tests.generate_snapshots

all: format check type-check test clean