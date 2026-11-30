"""Homepage catalog: hero, product grid, search and category filter."""

import json
import re

import pytest
from playwright.sync_api import expect

from techmart_qa.data.catalog import money
from techmart_qa.data.product import product
from techmart_qa.pages.home import HomePage


def test_shows_the_title(home, page):
    expect(page).to_have_title(re.compile("TechMart"))


def test_shows_the_logo(home):
    expect(home.logo).to_be_visible()
    expect(home.logo).to_contain_text("TechMart")


def test_shows_the_hero(home):
    expect(home.heading).to_have_text("Welcome to TechMart")
    expect(home.subtitle).to_contain_text("best tech accessories")


@pytest.mark.smoke
def test_shows_every_product(home, catalog):
    expect(home.product_grid).to_be_visible()
    expect(home.product_cards).to_have_count(len(catalog))


def test_shows_product_details(home, catalog):
    item = catalog[0]
    card = home.product_card(item.name)

    expect(card).to_have_count(1)
    expect(card.locator(".product-price")).to_have_text(f"${money(item.price)}")
    expect(card.locator(".product-stock")).to_contain_text(str(item.stock))
    expect(card.get_by_role("button", name="Add to Cart")).to_be_enabled()


def test_searches_products(home, shop):
    expected = sorted(item.name for item in shop.products.list(search="Keyboard").body)

    home.search("Keyboard")

    expect(home.product_names).to_have_text(expected)


def test_filters_by_category(home, shop):
    expected = shop.products.list(category="electronics").body

    home.filter_by_category("electronics")

    expect(home.product_cards).to_have_count(len(expected))
    expect(home.product_cards.locator(".product-category")).to_have_text(["electronics"] * len(expected))


def test_shows_an_empty_cart_count(home):
    expect(home.cart_count).to_have_text("0")


def test_shows_login_and_signup(home):
    expect(home.login_link).to_be_visible()
    expect(home.sign_up_link).to_be_visible()


@pytest.mark.parametrize(
    ("option", "key", "reverse"),
    [
        ("name", lambda item: item.name, False),
        ("price-low", lambda item: item.price, False),
        ("price-high", lambda item: item.price, True),
    ],
    ids=["name", "price-low", "price-high"],
)
def test_sorts_products(home, catalog, option, key, reverse):
    expected = [item.name for item in sorted(catalog, key=key, reverse=reverse)]

    home.sort_by(option)

    expect(home.product_names).to_have_text(expected)


def test_filters_by_max_price(home, shop):
    expected = sorted(item.name for item in shop.products.list(max_price=80).body)

    home.set_max_price(80)

    expect(home.max_price_value).to_have_text("80")
    expect(home.product_names).to_have_text(expected)


# --- Search edge cases -------------------------------------------------------


def test_empty_search_keeps_the_catalog(home, catalog):
    home.search("")

    expect(home.product_cards).to_have_count(len(catalog))


def test_unknown_search_shows_nothing(home):
    home.search("xyznonexistent123")

    expect(home.product_cards).to_have_count(0)
    expect(home.product_grid).to_contain_text("No products found")


def test_search_survives_markup(home):
    home.search('<script>alert("xss")</script>')

    expect(home.product_cards).to_have_count(0)
    expect(home.logo).to_be_visible()


def test_whitespace_search_matches_nothing(home):
    home.search("   ")

    # The API treats a whitespace search as a real query and does not trim it.
    expect(home.product_cards).to_have_count(0)


# --- Product API failures (network mocked) -----------------------------------


@pytest.mark.mocked
def test_empty_grid_when_products_fail(page):
    page.route(
        "**/api/products*",
        lambda route: route.fulfill(
            status=500,
            content_type="application/json",
            body=json.dumps({"error": "Internal server error"}),
        ),
    )
    home = HomePage(page).open()

    expect(home.product_cards).to_have_count(0)


@pytest.mark.mocked
def test_page_stays_usable_while_products_are_pending(page, catalog):
    # Hold the products request open instead of sleeping: deterministic and instant.
    pending = []
    page.route("**/api/products*", lambda route: pending.append(route))
    with page.expect_request("**/api/products*"):
        home = HomePage(page).open()

    expect(home.logo).to_be_visible()
    expect(home.search_input).to_be_editable()
    expect(home.product_cards).to_have_count(0)

    pending[0].continue_()

    expect(home.product_cards).to_have_count(len(catalog))


@pytest.mark.mocked
def test_shows_a_product_with_no_stock(page):
    catalog = [
        product(stock=0),
        product(id=2, name="Mechanical Keyboard", price=129.99, image="keyboard.svg", stock=8),
    ]
    page.route(
        "**/api/products*",
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(catalog),
        ),
    )
    home = HomePage(page).open()

    expect(home.product_cards).to_have_count(2)
    headphones = home.product_card("Wireless Headphones")
    expect(headphones.locator(".product-stock")).to_contain_text("Only 0 left")
    expect(headphones.get_by_role("button", name="Out of Stock")).to_be_disabled()


@pytest.mark.mocked
def test_keeps_the_page_when_products_time_out(page):
    page.route("**/api/products*", lambda route: route.abort("timedout"))
    home = HomePage(page).open()

    expect(home.logo).to_be_visible()
    expect(home.product_cards).to_have_count(0)
