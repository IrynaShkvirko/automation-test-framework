"""POST /api/checkout.

Orders change global stock, and tests run in parallel. Each test that places an order uses a
product no other test orders, so stock assertions never see another worker's order:
  product 1 - UI checkout (tests/ui/test_checkout.py)
  product 4 - stock assertion below
  product 5 - every other order placed here (stock not asserted)
"""

import pytest

from techmart_qa.api.http import ApiError
from techmart_qa.data.cart import cart_item
from techmart_qa.data.checkout import shipping_body

ORDER_PRODUCT = 5
STOCK_PRODUCT = 4


def test_places_an_order(client):
    client.cart.add(cart_item(ORDER_PRODUCT, 2))
    cart_total = client.cart.get().body.total
    shipping = shipping_body()

    response = client.checkout.place(shipping)

    order = response.body.order
    assert response.status_code == 200
    assert response.body.message == "Order placed successfully"
    assert [(item.product_id, item.quantity) for item in order.items] == [(ORDER_PRODUCT, 2)]
    assert order.total == cart_total
    assert order.shipping == shipping
    assert order.id > 0


def test_empties_the_cart(client):
    client.cart.add(cart_item(ORDER_PRODUCT, 1))

    client.checkout.place(shipping_body())

    assert client.cart.get().body.items == []


def test_reduces_stock_by_the_ordered_quantity(client):
    before = client.products.get_by_id(STOCK_PRODUCT).body.stock
    client.cart.add(cart_item(STOCK_PRODUCT, 2))

    client.checkout.place(shipping_body())

    assert client.products.get_by_id(STOCK_PRODUCT).body.stock == before - 2


def test_rejects_an_empty_cart(client):
    with pytest.raises(ApiError) as caught:
        client.checkout.place(shipping_body())

    assert caught.value.status_code == 400
    assert caught.value.error == "Cart is empty"


@pytest.mark.parametrize("missing", ["address", "city", "zip"])
def test_requires_shipping_fields(client, missing):
    client.cart.add(cart_item(ORDER_PRODUCT, 1))

    with pytest.raises(ApiError) as caught:
        client.checkout.place(shipping_body(**{missing: ""}))

    assert caught.value.status_code == 400
    assert caught.value.error == "Shipping information required"
    assert len(client.cart.get().body.items) == 1, "a rejected order must keep the cart"


def test_requires_shipping(client):
    client.cart.add(cart_item(ORDER_PRODUCT, 1))

    with pytest.raises(ApiError) as caught:
        client.checkout.place(None)

    assert caught.value.status_code == 400
    assert caught.value.error == "Shipping information required"
