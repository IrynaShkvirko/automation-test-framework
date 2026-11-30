"""Cart test data: API payloads for /api/cart."""


def cart_item(product_id: int = 1, quantity: int = 1) -> dict:
    return {"productId": product_id, "quantity": quantity}
