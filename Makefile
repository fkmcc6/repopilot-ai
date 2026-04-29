.PHONY: install test lint scan

install:
	pip install -e .[dev]

test:
	pytest

lint:
	ruff check .

scan:
	repopilot scan examples/sample_project --format markdown --output report.md
