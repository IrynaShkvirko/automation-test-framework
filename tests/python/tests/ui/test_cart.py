"""Cart page and add-to-cart behaviour."""

import json
import re

import pytest
from playwright.sync_api import expect

from techmart_qa.data.cart import cart_item
from techmart_qa.data.catalog import money
from techmart_qa.pages.login import LoginPage


@pytest.mark.smoke
def test_adds_an_item_from_the_homepage(home):
    home.add_first_product()

    expect(home.toast).to_contain_text("Added to cart")
    expect(home.cart_count).to_have_text("1")


def test_opens_the_cart_page(home, page):
    home.add_first_product()
    cart = home.open_cart()

    expect(page).to_have_url(re.compile(r"/cart.html$"))
    expect(cart.heading).to_have_text("Your Shopping Cart")
    expect(cart.items).to_have_count(1)


def test_shows_items_added_through_the_api(cart_page):
    cart = cart_page(cart_item(quantity=2))

    expect(cart.items).to_have_count(1)
    expect(cart.quantity).to_have_text("2")


def test_increases_quantity(cart_page):
    cart = cart_page(cart_item())
    cart.increase_quantity()

    expect(cart.quantity).to_have_text("2")


def test_removes_an_item(cart_page):
    cart = cart_page(cart_item())
    cart.remove_item()

    expect(cart.empty).to_be_visible()
    # The app hides stale .cart-item rows instead of removing them, so check what the user sees.
    expect(cart.content).to_be_hidden()


def test_clears_the_cart(cart_page):
    cart = cart_page(cart_item(), cart_item(product_id=2))
    cart.clear()

    expect(cart.empty).to_be_visible()
    # The app hides stale .cart-item rows instead of removing them, so check what the user sees.
    expect(cart.content).to_be_hidden()


def test_totals_the_line_items(cart_page, shop):
    price = shop.products.get_by_id(1).body.price
    cart = cart_page(cart_item(product_id=1, quantity=2))

    expect(cart.total).to_have_text(f"${money(price * 2)}")


def test_shows_an_empty_state(cart_page, page):
    cart = cart_page()
    expect(cart.empty).to_contain_text("Your cart is empty")

    cart.start_shopping()

    expect(page).to_have_url(re.compile(r"/$"))
    expect(page.get_by_role("heading", level=1)).to_have_text("Welcome to TechMart")


def test_adding_the_same_product_increases_quantity(home):
    times = 3

    for _ in range(times):
        home.add_first_product()

    expect(home.cart_count).to_have_text(str(times))


def test_cart_page_can_be_opened_directly(cart_page):
    cart = cart_page()

    expect(cart.logo).to_be_visible()
    expect(cart.empty).to_be_visible()


def test_cart_survives_navigation(home, page):
    home.add_first_product()
    LoginPage(page).open()
    home.open()

    expect(home.cart_count).to_have_text("1")


# --- Cart API failures (network mocked) --------------------------------------


@pytest.mark.mocked
def test_shows_an_error_when_add_to_cart_fails(home, page, catalog):
    expect(home.product_cards).to_have_count(len(catalog))

    def fail_post(route):
        if route.request.method == "POST":
            route.fulfill(
                status=400,
                content_type="application/json",
                body=json.dumps({"error": "Insufficient stock"}),
            )
            return
        route.continue_()

    page.route("**/api/cart", fail_post)
    home.add_first_product()

    expect(home.toast).to_have_class(re.compile(r"\berror\b"))
    expect(home.toast).to_have_text("Insufficient stock")
    expect(home.cart_count).to_have_text("0")
