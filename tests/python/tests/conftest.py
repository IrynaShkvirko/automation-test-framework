"""Shared fixtures for every suite (api/, ui/, a11y/).

Layout:
  * base_url        - one app URL for API and browser, from BASE_URL / .env
  * session guard   - fail fast when TechMart is not running; reset seed stock/users once per run
  * API clients     - `client` (own context) and `shop` (shares the browser's cookies)
  * page objects    - opened pages, with the cart prepared through the API
  * auto markers    - tests get `api` / `ui` / `a11y` from the folder they live in
  * allure labels   - suite (api/ui/a11y) and feature (file name) set automatically
"""

import json
import urllib.error
import urllib.request
import warnings
from pathlib import Path

import allure
import pytest
from playwright.sync_api import Playwright

from techmart_qa.api.client import ApiClient
from techmart_qa.api.models import Product
from techmart_qa.config import settings
from techmart_qa.data.cart import cart_item
from techmart_qa.pages.cart import CartPage
from techmart_qa.pages.checkout import CheckoutPage
from techmart_qa.pages.home import HomePage
from techmart_qa.pages.login import LoginPage
from techmart_qa.pages.register import RegisterPage

_SUITES = {"api", "ui", "a11y"}


def pytest_collection_modifyitems(config, items):
    for item in items:
        suite = Path(item.fspath).parent.name
        if suite in _SUITES:
            item.add_marker(getattr(pytest.mark, suite))


@pytest.fixture(autouse=True)
def _allure_labels(request):
    path = Path(request.node.fspath)
    allure.dynamic.suite(path.parent.name)
    allure.dynamic.feature(path.stem.removeprefix("test_"))


def pytest_sessionstart(session):
    """Restore seed stock and users once per run (controller process only, not each xdist worker).

    Needs the app's test API (`npm run start:test`). Without it the run continues on whatever
    state the server has accumulated, e.g. stock lowered by earlier orders.
    """
    if hasattr(session.config, "workerinput"):
        return
    request = urllib.request.Request(f"{settings.base_url}/api/test/reset", method="POST")
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            warnings.warn(
                "TechMart test API is off, so seed data was not reset. Start the app with `npm run start:test`.",
                stacklevel=1,
            )
    except OSError:
        pass  # app not running: the techmart_is_running fixture reports it


# --- Settings -----------------------------------------------------------------


@pytest.fixture(scope="session")
def base_url():
    # Single source of truth for the app URL: techmart_qa.config (BASE_URL env var / .env).
    # pytest-playwright uses this fixture, so page.goto("/cart.html") resolves against it.
    return settings.base_url


# --- Session guard ------------------------------------------------------------


@pytest.fixture(scope="session", autouse=True)
def techmart_is_running(playwright: Playwright):
    probe = playwright.request.new_context(base_url=settings.base_url)
    try:
        response = probe.get("/api/health")
    except Exception as exc:
        pytest.exit(f"TechMart is not running at {settings.base_url}. Start it with: cd sample-app && npm run start:test ({exc})")
    finally:
        probe.dispose()
    if not response.ok:
        pytest.exit(f"TechMart health check failed: {response.status} {response.text()}")


# --- API clients --------------------------------------------------------------


# Every fixture below starts from an empty cart without clearing anything: the server keys carts by
# session cookie, and each test gets a fresh request context / browser context, hence a fresh session.


@pytest.fixture
def client(playwright: Playwright):
    """API client with its own context (own session), for HTTP-level tests."""
    api = ApiClient.open(playwright)
    try:
        yield api
    finally:
        api.close()


@pytest.fixture
def shop(page):
    """API client sharing the browser's cookies: setup done here is what the page sees."""
    return ApiClient.bound(page.context.request)


@pytest.fixture
def catalog(shop) -> list[Product]:
    """The live product list, for expected values that must not be hardcoded."""
    return shop.products.list().body


# --- Page objects -------------------------------------------------------------


@pytest.fixture
def home(page):
    return HomePage(page).open()


@pytest.fixture
def login(page):
    return LoginPage(page).open()


@pytest.fixture
def register(page):
    return RegisterPage(page).open()


@pytest.fixture
def checkout(page, shop):
    shop.cart.add(cart_item())
    return CheckoutPage(page).open()


@pytest.fixture
def empty_checkout(page):
    return CheckoutPage(page).open()


@pytest.fixture
def cart_page(page, shop):
    """Factory: put `items` in the cart through the API, then open the cart page.

    cart_page()                                   -> empty cart
    cart_page(cart_item(quantity=2))              -> one line, quantity 2
    cart_page(cart_item(), cart_item(product_id=2)) -> two lines
    """

    def open_cart(*items: dict) -> CartPage:
        for item in items:
            shop.cart.add(item)
        return CartPage(page).open()

    return open_cart
