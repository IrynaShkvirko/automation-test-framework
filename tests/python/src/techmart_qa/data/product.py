"""Product test data: catalog entries for mocked /api/products responses."""

from techmart_qa.api.models import Product


def product(**overrides) -> dict:
    """A valid catalog entry as JSON-ready dict. Validated against the API contract."""
    item = {
        "id": 1,
        "name": "Wireless Headphones",
        "price": 79.99,
        "category": "electronics",
        "image": "headphones.svg",
        "stock": 15,
    }
    item.update(overrides)
    return Product.model_validate(item).model_dump(by_alias=True)
