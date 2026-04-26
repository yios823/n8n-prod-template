.PHONY: setup audit test lint clean

VENV ?= .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

setup:
	python3 -m venv $(VENV)
	$(PIP) install -U pip
	$(PIP) install -e ".[dev]"
	@echo "✓ setup complete"

audit:
	$(PY) -m n8n_audit.cli $(if $(FILE),$(FILE),workflows)

test:
	$(PY) -m pytest

lint:
	$(VENV)/bin/ruff check src tests

clean:
	rm -rf .pytest_cache .ruff_cache build dist *.egg-info
