"""Accessibility checks axe cannot make: keyboard focus order and heading outline."""

from itertools import pairwise

import pytest
from playwright.sync_api import expect


@pytest.mark.skip_browser("webkit")  # Safari only tabs to links when "Press Tab to highlight each item" is on
def test_tab_order_follows_the_header(home, page):
    expected_order = [
        home.logo,
        home.search_input,
        home.search_button,
        home.cart_link,
        home.login_link,
        home.sign_up_link,
        home.category_filter,
    ]

    for element in expected_order:
        page.keyboard.press("Tab")
        expect(element).to_be_focused()


# Known app defects: remove the entry when the app is fixed (strict xfail then fails to remind you).
KNOWN_HEADING_BUGS = {
    "cart_with_item": "cart.html renders each line item as <h3> directly under the <h1>, before the <h2> summary",
}


def test_headings_form_an_outline(any_page, page, request):
    page_name = request.node.callspec.params["any_page"]
    if page_name in KNOWN_HEADING_BUGS:
        request.applymarker(pytest.mark.xfail(strict=True, reason=KNOWN_HEADING_BUGS[page_name]))

    headings = page.locator("h1, h2, h3, h4, h5, h6")
    levels = [int(tag[1]) for tag in headings.evaluate_all("els => els.map(el => el.tagName)")]

    assert levels, "page has no headings"
    assert levels.count(1) == 1, f"expected exactly one h1, got {levels.count(1)}"
    for previous, current in pairwise(levels):
        assert current - previous <= 1, f"heading level jumps from h{previous} to h{current}"
