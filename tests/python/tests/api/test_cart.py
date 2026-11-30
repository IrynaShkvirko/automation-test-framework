import pytest

from techmart_qa.api.http import ApiError
from techmart_qa.data.cart import cart_item
from techmart_qa.data.catalog import money


def test_starts_empty(client):
    response = client.cart.get()

    assert response.status_code == 200
    assert response.body.items == []
    assert response.body.total == "0.00"


def test_adds_an_item(client):
    response = client.cart.add(cart_item(1, 2))

    assert response.status_code == 200
    assert response.body.message == "Added to cart"
    assert len(response.body.cart) == 1
    assert response.body.cart[0].product_id == 1
    assert response.body.cart[0].quantity == 2


def test_rejects_unknown_product(client):
    with pytest.raises(ApiError) as caught:
        client.cart.add(cart_item(999, 1))

    assert caught.value.status_code == 404
    assert caught.value.error == "Product not found"


def test_updates_quantity(client):
    client.cart.add(cart_item(1, 1))

    response = client.cart.update_quantity(1, 5)

    assert response.status_code == 200
    assert response.body.cart[0].quantity == 5


def test_removes_an_item(client):
    client.cart.add(cart_item(1, 1))

    response = client.cart.remove(1)

    assert response.status_code == 200
    assert client.cart.get().body.items == []


def test_clears_the_cart(client):
    client.cart.add(cart_item(1, 1))
    client.cart.add(cart_item(2, 1))

    response = client.cart.clear()

    assert response.status_code == 200
    assert client.cart.get().body.items == []


def test_adding_the_same_product_accumulates_quantity(client):
    client.cart.add(cart_item(1, 1))

    response = client.cart.add(cart_item(1, 2))

    assert [(item.product_id, item.quantity) for item in response.body.cart] == [(1, 3)]


def test_joins_products_and_totals_the_cart(client):
    price = client.products.get_by_id(2).body.price
    client.cart.add(cart_item(2, 3))

    cart = client.cart.get().body

    assert cart.items[0].product.id == 2
    assert cart.total == money(price * 3)


def test_rejects_more_than_the_stock(client):
    # Product 3 is never ordered by any test, so its stock cannot change under a parallel run.
    stock = client.products.get_by_id(3).body.stock

    with pytest.raises(ApiError) as caught:
        client.cart.add(cart_item(3, stock + 1))

    assert caught.value.status_code == 400
    assert caught.value.error == "Insufficient stock"
    assert client.cart.get().body.items == []


def test_setting_quantity_to_zero_removes_the_item(client):
    client.cart.add(cart_item(1, 2))

    response = client.cart.update_quantity(1, 0)

    assert response.body.cart == []


def test_rejects_updating_an_item_not_in_the_cart(client):
    with pytest.raises(ApiError) as caught:
        client.cart.update_quantity(1, 2)

    assert caught.value.status_code == 404
    assert caught.value.error == "Item not in cart"
