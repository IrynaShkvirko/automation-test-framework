# TechMart tests (Playwright + Python)

## Layout

```
src/techmart_qa/        framework code (importable package)
  config.py             settings: BASE_URL from env or .env
  api/                  ApiClient, http transport, response models, one controller per resource
  pages/                page objects (role/label locators)
  data/                 test data: API payloads, frozen dataclasses, seed-data facts
tests/
  conftest.py           shared fixtures: health guard, API clients, catalog, page objects, cart_page factory
  api/                  HTTP tests            (marker: api)
  ui/                   browser tests by feature: auth, catalog, cart, checkout  (marker: ui)
  a11y/                 axe-core scan of every page + focus order and heading outline  (marker: a11y)
```

## Setup

```bash
cd tests/python
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
playwright install chromium
cp .env.example .env        # optional, defaults to http://localhost:3000
pre-commit install          # from the repo root: ruff + basic hygiene on every commit
```

Start the app first: `cd sample-app && npm run start:test`.
`start:test` enables `POST /api/test/reset`; pytest calls it once at the start of every run to restore
seed stock and users. With plain `npm start` the tests still run, with a warning that nothing was reset.

Or start that same test-mode server in Docker, from the repo root: `docker compose up app`.

## Docker

`tests/python/Dockerfile` installs the suite and Chromium. From the repo root, Compose starts the
app with the test API, waits until `/api/health` succeeds, then runs pytest with
`BASE_URL=http://app:3000`:

```bash
docker compose up --abort-on-container-exit --exit-code-from tests
```

Allure results are written to `tests/python/allure-results`. Pass extra pytest arguments with
`docker compose run --rm tests pytest -m smoke`.

## Running

```bash
pytest                       # everything
pytest -n auto               # in parallel (each test has its own server session and cart)
pytest tests/api             # one suite (or: -m api / -m ui / -m a11y)
pytest -m smoke              # critical path only
pytest -m "ui and not mocked"
pytest --browser firefox     # chromium is the default
allure serve allure-results  # report from the last run
ruff check . && ruff format .
```

## Conventions

- **Locators**: `get_by_role` / `get_by_label` first; CSS only for elements without a role or name.
  A role locator that stops matching is an accessibility regression, not just a broken test.
- **Expected values**: ask the API (`catalog`, `shop.products...`) instead of hardcoding seed numbers.
  `data/catalog.py` holds the few facts that are the spec itself (seed size, tax rate).
- **Test data**: start from a named value and change one field:
  `replace(valid_order(), zip_code="abc")`.
- **API contracts**: controllers validate every response against `api/models.py`; an extra,
  missing or retyped field fails the test with a pydantic `ValidationError`. Error responses are
  checked too: `ApiError.error` holds the app's message (`{"error": "..."}`).
- **Fresh state per test**: every test gets a new browser/request context, so a new server session
  and an empty cart. Fixtures never need to clear anything.
- **Orders and parallel runs**: placing an order lowers global stock. Each test that orders uses a
  product no other test orders (see the docstring in `tests/api/test_checkout.py`); keep it that way.
- **Toasts**: assert the toast's text or type class, not visibility; it hides itself after 3 s.
- **Known app bugs**: `pytest.mark.xfail(strict=True, reason=...)`, so a fix shows up as XPASS.
- **Flaky tests**: `@pytest.mark.skip(reason="flaky: <issue link>")`, then fix or delete it.

## Things to know

- **Stock and users are global server state.** Orders lower stock and registrations add users until
  the server restarts or the test API resets them (automatic with `npm run start:test`).
- **Lock file**: dependencies use compatible ranges in `pyproject.toml`. For fully reproducible
  installs, generate a lock with `uv lock` (or `pip-compile`) and commit it.
