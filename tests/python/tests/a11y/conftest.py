"""Pages scanned by the a11y suite: fixture name -> page in a representative state."""

import pytest

from techmart_qa.data.cart import cart_item

# Fixture names from tests/conftest.py (plus cart_with_item below), in the order they appear in reports.
PAGES = ["home", "login", "register", "cart_with_item", "checkout"]


@pytest.fixture
def cart_with_item(cart_page):
    return cart_page(cart_item())


@pytest.fixture(params=PAGES)
def any_page(request, page):
    """Open each page in turn and wait until its dynamic content has loaded."""
    page_object = request.getfixturevalue(request.param)
    page.wait_for_load_state("networkidle")
    return page_object
