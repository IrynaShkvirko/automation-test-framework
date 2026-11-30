# TechMart

A small e-commerce store and a Python test suite for it. The store is an Express app with a product catalog, cart, registration, login, and checkout. The tests use Playwright and pytest for the API, the UI, and accessibility.

## Layout

```
sample-app/          the store (Node, port 3000)
tests/python/        Playwright + pytest suite (package techmart-qa)
docker-compose.yml   store and tests in containers
```

`sample-app/README.md` lists the API. `tests/python/README.md` covers the suite layout, markers, and conventions.

## Demo account

- Email: `demo@techmart.com`
- Password: `demo123`

## Run the store

```bash
cd sample-app
npm install
npm start
```

Open http://localhost:3000.

For automated tests, start the store with `npm run start:test`. That enables `POST /api/test/reset`, and pytest calls it once per run to restore seed stock and users. Plain `npm start` leaves that endpoint off.

## Run the tests

Python 3.12 is required.

```bash
cd tests/python
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
playwright install chromium
pytest
```

The suite expects the store at http://localhost:3000. Override that with `BASE_URL` or a `.env` file copied from `tests/python/.env.example`.

```bash
pytest -m smoke          # critical path
pytest -m api            # HTTP only
pytest tests/ui --headed --slowmo 500
```

## Docker

From the repo root, with port 3000 free:

```bash
docker compose up app
```

That serves the store on http://localhost:3000 with the test reset API on. Stop it with `docker compose down`.

To run the suite against that container:

```bash
docker compose up --abort-on-container-exit --exit-code-from tests
```

Allure results are written to `tests/python/allure-results`. A subset is `docker compose run --rm tests pytest -m smoke`.
