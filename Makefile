# Shortcuts for common commands. Run `make help` to list them.
# On Windows use Git Bash, or copy the command after the target name into PowerShell.

APP_ENV ?= dev
BROWSER ?= chromium
export APP_ENV

OPENAPI_URL = https://gauravkhurana.com/practise-api/openapi.yaml

.PHONY: help install lint format test test-smoke test-api test-ui report gen-api-models docker-test clean

help:
	@echo "install         Install dependencies and the Chromium browser"
	@echo "lint            ruff + mypy"
	@echo "format          Auto-fix lint issues and format code"
	@echo "test            All tests                 (APP_ENV=stage, BROWSER=firefox to change)"
	@echo "test-smoke      Smoke tests only"
	@echo "test-api        API tests only"
	@echo "test-ui         UI + E2E tests only"
	@echo "report          Open the Allure report (needs the Allure CLI)"
	@echo "gen-api-models  Regenerate Pydantic models from the OpenAPI spec"
	@echo "docker-test     Run smoke tests inside Docker"
	@echo "clean           Delete reports and caches"

install:
	uv sync
	uv run playwright install --with-deps chromium

lint:
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy src

format:
	uv run ruff check --fix .
	uv run ruff format .

test:
	uv run pytest --browser $(BROWSER) -n auto

test-smoke:
	uv run pytest -m smoke --browser $(BROWSER) -n auto

test-api:
	uv run pytest tests/api -n auto

test-ui:
	uv run pytest tests/ui tests/e2e --browser $(BROWSER) -n auto

report:
	allure serve reports/allure-results

gen-api-models:
	uv run datamodel-codegen \
		--url $(OPENAPI_URL) \
		--input-file-type openapi \
		--output src/framework/api/models/_generated.py \
		--output-model-type pydantic_v2.BaseModel \
		--target-python-version 3.12 \
		--use-standard-collections \
		--use-union-operator \
		--use-schema-description \
		--field-constraints \
		--snake-case-field \
		--use-double-quotes

docker-test:
	docker compose -f docker/docker-compose.yml run --rm --build tests

clean:
	rm -rf reports .pytest_cache .mypy_cache .ruff_cache
