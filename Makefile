.PHONY: format check type-check clean run-cmd run-pdf all

format:
	ruff format .

check:
	ruff check .

type-check:
	uvx ty check ./src/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .ruff_cache

run-cmd:
	uv run -m src.main --output cmd

run-pdf:
	uv run -m src.main --output pdf

all: format check type-check clean