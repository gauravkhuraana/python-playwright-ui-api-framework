# Python Playwright UI + API Test Framework

A small, readable test framework for:

- **UI tests** with [Playwright](https://playwright.dev/python/) against
  [test-automation-play](https://gauravkhurana.com/test-automation-play/)
- **API tests** with [httpx](https://www.python-httpx.org/) against the
  [Bill Payment practice API](https://gauravkhurana.com/practise-api/)
- **E2E tests** that use both

Everything runs with **pytest**.

| What | Tool |
| --- | --- |
| Test runner | pytest, pytest-xdist (parallel), pytest-rerunfailures |
| UI | pytest-playwright (Chromium, Firefox, WebKit) |
| API | httpx (async) + tenacity (retries) |
| Response models | Pydantic, generated from the OpenAPI spec |
| Config | pydantic-settings: YAML per environment + `.env` + env vars |
| Reports | pytest-html, Allure |
| Package manager | [uv](https://docs.astral.sh/uv/) |

## Quick start

```powershell
# 1. Install uv (once)
winget install --id astral-sh.uv

# 2. Install dependencies and a browser
uv sync
uv run playwright install chromium

# 3. Run the tests
uv run pytest -n auto
```

Results: open `reports/pytest-report.html`. Failed UI tests also get a screenshot,
video and Playwright trace in `reports/test-results/`
(open a trace with `uv run playwright show-trace <file>.zip`).

No `.env` is needed to start: defaults point at the public practice API and its demo
credentials. Copy `.env.example` to `.env` when you want to change something.

## Running a subset

```powershell
uv run pytest -m smoke                    # only smoke tests
uv run pytest tests/api                   # only API tests (or: -m api)
uv run pytest tests/ui --headed           # watch the browser
uv run pytest tests/ui --browser firefox  # another browser
uv run pytest -m "smoke or regression"    # combine markers
uv run pytest -k billers                  # by test name
uv run pytest --reruns 2                  # retry failed tests
```

| Marker | Meaning |
| --- | --- |
| `smoke` | Critical checks, run on every PR |
| `regression` | Wider coverage, run nightly |
| `api` / `ui` / `e2e` | Added automatically from the folder name |
| `slow` | Long-running tests |

## Project layout

```
config/                   dev.yaml, stage.yaml, prod.yaml
src/framework/
  config/settings.py      all settings in one class
  api/client.py           AsyncApiClient: auth, retries, Allure logging
  api/auth.py             ApiKeyAuth, BearerAuth, BasicAuth, OAuth2ClientCredentialsAuth
  api/services/           one class per API resource (billers, users, ...)
  api/models/             Pydantic models generated from the OpenAPI spec
  ui/base_page.py         BasePage
  ui/pages/               one class per page
  data/factories.py       Faker-based request bodies
  secrets/                optional Azure Key Vault lookup
tests/
  api/  ui/  e2e/
conftest.py               shared fixtures (settings, api_client, *_service)
```

How a test flows:

```
test  ->  fixture (e.g. billers_service)  ->  BillersService  ->  AsyncApiClient  ->  API
test  ->  page (pytest-playwright)        ->  HomePage        ->  BasePage        ->  browser
```

## Writing tests

**API test**: ask for a service fixture, call it, assert on the response.

```python
from framework.api.models import BillersListResponse


async def test_list_billers(billers_service):
    resp = await billers_service.list(limit=5)

    assert resp.status_code == 200
    BillersListResponse.model_validate(resp.json())  # optional: check the response shape
```

Tests are plain `async def`; no decorator is needed (`asyncio_mode = "auto"`).
Need data that is cleaned up afterwards? Use `created_user` / `created_biller`
from `tests/api/conftest.py`, or add your own in the same style.

**UI test**: ask for `page`, use a page object.

```python
def test_home_page_loads(page):
    HomePage(page).open().expect_loaded()
```

**New API resource**: add a class in `api/services/` that extends `BaseService`,
export it in `services/__init__.py`, add a fixture in `conftest.py`.

**New page**: add a class in `ui/pages/` that extends `BasePage`, set `path`,
add locators as properties, export it in `pages/__init__.py`.

## Configuration

`APP_ENV` picks the YAML file (default `dev`). A value is taken from the first place
that has it:

1. Environment variable, e.g. `API_TIMEOUT_S=60`
2. `.env` file
3. `config/<APP_ENV>.yaml`
4. Default in `src/framework/config/settings.py`

```powershell
$env:APP_ENV = "stage"; uv run pytest -m smoke
```

**Azure Key Vault (optional)**: set `USE_KEYVAULT=true` and `KEYVAULT_NAME`. Secrets are
read as `<env>-<name>`, e.g. `dev-api-key`, using `az login` locally or GitHub OIDC in
CI. If Key Vault is off or a secret is missing, the value from settings is used.

## Code quality

```powershell
uv run ruff check .          # lint
uv run ruff format .         # format
uv run mypy src              # type check
uv run pre-commit install    # run ruff on every commit
```

## API models

`src/framework/api/models/_generated.py` is generated from the OpenAPI spec.
Regenerate it when the API changes:

```powershell
make gen-api-models
```

## Reports

- **pytest-html**: `reports/pytest-report.html`, created on every run.
- **Allure**: results go to `reports/allure-results`. View them with
  `allure serve reports/allure-results` (needs the [Allure CLI](https://allurereport.org/docs/install/)),
  or with Docker: `docker compose -f docker/docker-compose.yml up allure` and open
  http://localhost:5050. Each API call is attached to the report.

## Docker

```powershell
docker compose -f docker/docker-compose.yml run --rm --build tests
```

Runs the smoke tests in the official Playwright image. Reports land in `reports/`.
When you upgrade `playwright`, update the image tag in `docker/Dockerfile` to match.

## CI (GitHub Actions)

- `.github/workflows/ci.yml`: lint, then API tests once and UI tests on Chromium,
  Firefox and WebKit. Runs on push, PR, nightly (smoke + regression) and manually
  (choose markers and environment).
- `.github/workflows/publish-allure.yml`: after CI on `main`, publishes one Allure
  report to GitHub Pages. Enable it in **Settings > Pages > Source: gh-pages branch**.

To use Key Vault in CI, set repo variables `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`,
`AZURE_SUBSCRIPTION_ID` and `KEYVAULT_NAME`.
