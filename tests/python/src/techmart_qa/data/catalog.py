"""Facts about the app's seed data and pricing rules, named in one place.

Prefer asking the API for expected values in a test (``shop.products.list()``).
Use these constants only where the seed data itself is what is being specified.
"""

SEED_PRODUCT_COUNT = 6
TAX_RATE = 0.08  # checkout.html: tax = subtotal * 0.08


def money(amount: float) -> str:
    """Format an amount the way the UI and API show it: 2 decimals, no currency sign."""
    return f"{amount:.2f}"
