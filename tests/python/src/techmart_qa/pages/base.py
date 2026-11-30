"""Base page object.

Locator policy: find things the way a user (or a screen reader) does.
  1. get_by_role(..., name=...) for buttons, links, headings
  2. get_by_label(...) for form fields
  3. CSS ids/classes only for elements with no accessible role or name
     (status text, toast, repeated product/cart cards).
A role or label locator that stops matching is also an accessibility regression.
"""

from typing import Self

from playwright.sync_api import Locator
from playwright.sync_api import Page


class BasePage:
    path = "/"

    def __init__(self, page: Page):
        self.page = page
        # No role=status in the app. The toast hides itself after 3 s but keeps its text and type class,
        # so assert text/class (race-free) rather than visibility (can miss the 3 s window on slow CI).
        self.toast = page.locator("#toast")
        self.logo = page.get_by_role("link", name="TechMart")
        self.heading = page.get_by_role("heading", level=1)

    def open(self) -> Self:
        self.page.goto(self.path)
        return self

    def is_invalid(self, field: Locator) -> bool:
        return field.evaluate("el => !el.checkValidity()")
