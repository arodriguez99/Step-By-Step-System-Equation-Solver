.PHONY: format check type-check clean run all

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

run:
	uv run -m src.main

all: format check type-check clean