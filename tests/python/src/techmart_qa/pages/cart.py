from typing import Self

from techmart_qa.pages.base import BasePage


class CartPage(BasePage):
    path = "/cart.html"

    def __init__(self, page):
        super().__init__(page)
        self.content = page.locator("#cartContent")  # line items + summary; hidden when the cart is empty
        self.items = page.locator(".cart-item")
        self.quantity = page.locator(".qty-value")
        self.empty = page.locator("#emptyCart")
        self.total = page.locator("#total")
        self.increase_button = page.get_by_role("button", name="+", exact=True)
        self.remove_button = page.get_by_role("button", name="Remove item")
        self.clear_button = page.get_by_role("button", name="Clear Cart")
        self.start_shopping_link = page.get_by_role("link", name="Start Shopping")

    def increase_quantity(self) -> Self:
        self.increase_button.first.click()
        return self

    def remove_item(self) -> Self:
        self.remove_button.first.click()
        return self

    def clear(self) -> Self:
        self.clear_button.click()
        return self

    def start_shopping(self) -> Self:
        self.start_shopping_link.click()
        return self
