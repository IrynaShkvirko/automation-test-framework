import pytest

from techmart_qa.api.http import ApiError
from techmart_qa.data.catalog import SEED_PRODUCT_COUNT


def test_lists_every_product(client):
    response = client.products.list()

    assert response.status_code == 200
    assert len(response.body) == SEED_PRODUCT_COUNT


def test_filters_by_category(client):
    response = client.products.list(category="electronics")

    assert response.status_code == 200
    assert len(response.body) > 0
    assert all(product.category == "electronics" for product in response.body)


def test_filters_by_search_term(client):
    response = client.products.list(search="keyboard")

    assert response.status_code == 200
    assert len(response.body) == 1
    assert "keyboard" in response.body[0].name.lower()


def test_returns_one_product(client):
    response = client.products.get_by_id(1)

    assert response.status_code == 200
    assert response.body.id == 1
    assert response.body.name
    assert response.body.price


def test_missing_product_is_not_found(client):
    with pytest.raises(ApiError) as caught:
        client.products.get_by_id(999)

    assert caught.value.status_code == 404
    assert caught.value.error == "Product not found"


@pytest.mark.parametrize(
    ("min_price", "max_price"),
    [(50, None), (None, 50), (50, 90)],
    ids=["min-only", "max-only", "range"],
)
def test_filters_by_price(client, min_price, max_price):
    def in_range(price: float) -> bool:
        return (min_price is None or price >= min_price) and (max_price is None or price <= max_price)

    expected = {product.id for product in client.products.list().body if in_range(product.price)}

    response = client.products.list(min_price=min_price, max_price=max_price)

    assert expected, "the price range should match at least one seed product"
    assert {product.id for product in response.body} == expected
