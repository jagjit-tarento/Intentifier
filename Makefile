.PHONY: check test

check:
	poetry run ruff check src tests scripts
	poetry run ruff format --check src tests scripts

test:
	poetry run pytest tests/unit/ -v
