"""Checkout test data: the checkout form (UI) and the /api/checkout payload.

Start from ``valid_order()`` and change only what a test is about:

    replace(valid_order(), zip_code="abc")
    replace(valid_order(), card_number="1234567890123456")
"""

from dataclasses import dataclass
from dataclasses import field
from datetime import date


def future_expiry(years_ahead: int = 1) -> str:
    """Card expiry as MMYY, always in the future so the default order never goes stale."""
    return f"12{(date.today().year + years_ahead) % 100:02d}"


def formatted_expiry(expiry: str) -> str:
    """How the checkout form displays an MMYY expiry: MM/YY."""
    return f"{expiry[:2]}/{expiry[2:]}"


def formatted_card_number(card_number: str) -> str:
    """How the checkout form displays a card number: groups of four digits."""
    return " ".join(card_number[i : i + 4] for i in range(0, len(card_number), 4))


@dataclass(frozen=True)
class CheckoutData:
    first_name: str = "John"
    last_name: str = "Doe"
    address: str = "123 Main Street"
    city: str = "Grand Rapids"
    state: str = "MI"
    zip_code: str = "49501"
    phone: str = "555-123-4567"
    card_name: str = "John Doe"
    card_number: str = "4111111111111111"  # published Visa test number
    expiry: str = field(default_factory=future_expiry)
    cvv: str = "123"


def valid_order() -> CheckoutData:
    return CheckoutData()


def shipping_body(order: CheckoutData | None = None, **overrides) -> dict:
    """The /api/checkout `shipping` payload for an order (the API never receives card data)."""
    order = order or valid_order()
    body = {
        "firstName": order.first_name,
        "lastName": order.last_name,
        "address": order.address,
        "address2": "",
        "city": order.city,
        "state": order.state,
        "zip": order.zip_code,
        "phone": order.phone,
    }
    body.update(overrides)
    return body
