"""Checkout form, order summary and order placement."""

import re
from dataclasses import replace

import pytest
from playwright.sync_api import expect

from techmart_qa.data.catalog import TAX_RATE
from techmart_qa.data.catalog import money
from techmart_qa.data.checkout import formatted_card_number
from techmart_qa.data.checkout import formatted_expiry
from techmart_qa.data.checkout import valid_order


def test_sends_an_empty_cart_back_to_the_cart(empty_checkout, page):
    expect(page).to_have_url(re.compile(r"/cart.html$"))
    expect(empty_checkout.empty_cart).to_contain_text("Your cart is empty")


def test_accepts_every_field(checkout):
    order = valid_order()
    checkout.fill(order)

    expect(checkout.first_name).to_have_value(order.first_name)
    expect(checkout.last_name).to_have_value(order.last_name)
    expect(checkout.address).to_have_value(order.address)
    expect(checkout.city).to_have_value(order.city)
    expect(checkout.state).to_have_value(order.state)
    expect(checkout.zip_code).to_have_value(order.zip_code)
    expect(checkout.phone).to_have_value(order.phone)
    expect(checkout.card_name).to_have_value(order.card_name)
    expect(checkout.card_number).to_have_value(formatted_card_number(order.card_number))
    expect(checkout.expiry).to_have_value(formatted_expiry(order.expiry))
    expect(checkout.cvv).to_have_value(order.cvv)


def test_shows_the_order_summary(checkout, shop):
    price = shop.products.get_by_id(1).body.price

    expect(checkout.summary).to_be_visible()
    expect(checkout.order_items).to_have_count(1)
    expect(checkout.subtotal).to_have_text(f"${money(price)}")
    expect(checkout.total).to_have_text(f"${money(price * (1 + TAX_RATE))}")


def test_calculates_tax(checkout, shop):
    price = shop.products.get_by_id(1).body.price

    expect(checkout.tax).to_have_text(f"${money(price * TAX_RATE)}")


def test_groups_the_card_number(checkout):
    checkout.card_number.fill("1234567890123456")

    expect(checkout.card_number).to_have_value("1234 5678 9012 3456")


def test_formats_the_expiry(checkout):
    checkout.expiry.fill("1225")

    expect(checkout.expiry).to_have_value("12/25")


# Lowers product 1's stock on the server; the session-start reset (npm run start:test) restores it.
@pytest.mark.smoke
def test_places_an_order(checkout, shop):
    checkout.fill(valid_order()).place_order()

    expect(checkout.confirmation).to_be_visible()
    expect(checkout.confirmation).to_contain_text("Order Confirmed")
    expect(checkout.order_id).to_have_text(re.compile(r"^\d+$"))
    assert shop.cart.get().body.items == [], "placing an order should empty the cart"


def test_requires_shipping_fields(checkout):
    checkout.place_order()

    assert checkout.is_invalid(checkout.first_name)
    expect(checkout.confirmation).to_be_hidden()


def test_rejects_a_non_numeric_zip(checkout):
    checkout.fill_shipping(replace(valid_order(), zip_code="abc")).place_order()

    assert checkout.is_invalid(checkout.zip_code)
    expect(checkout.confirmation).to_be_hidden()
