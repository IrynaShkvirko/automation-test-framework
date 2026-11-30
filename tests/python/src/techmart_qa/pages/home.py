import re
from typing import TYPE_CHECKING

from techmart_qa.pages.base import BasePage

if TYPE_CHECKING:
    from techmart_qa.pages.cart import CartPage


class HomePage(BasePage):
    path = "/"

    def __init__(self, page):
        super().__init__(page)
        self.subtitle = page.locator(".hero p")
        self.product_grid = page.locator("#productGrid")
        self.product_cards = page.locator(".product-card")
        self.search_input = page.get_by_role("textbox", name="Search products")
        self.search_button = page.get_by_role("button", name="Search", exact=True)
        self.category_filter = page.get_by_label("Category")
        self.max_price_slider = page.get_by_label("Max Price")
        self.max_price_value = page.locator("#priceValue")
        self.sort_select = page.get_by_label("Sort by")
        self.product_names = self.product_cards.get_by_role("heading")
        self.cart_count = page.locator("#cartCount")
        self.cart_link = page.get_by_role("link", name=re.compile(r"Cart \(\d+\)"))
        self.auth_area = page.locator("#authArea")
        self.login_link = self.auth_area.get_by_role("link", name="Login")
        self.sign_up_link = self.auth_area.get_by_role("link", name="Sign Up")
        self.logout_button = self.auth_area.get_by_role("button", name="Logout")
        self.add_buttons = page.get_by_role("button", name="Add to Cart")

    def search(self, term: str) -> "HomePage":
        with self.page.expect_response("**/api/products*"):
            self.search_input.fill(term)
            self.search_button.click()
        return self

    def filter_by_category(self, category: str) -> "HomePage":
        with self.page.expect_response("**/api/products*"):
            self.category_filter.select_option(category)
        return self

    def set_max_price(self, price: int) -> "HomePage":
        # The slider reloads products on `change`; fill() on a range input fires input + change.
        with self.page.expect_response("**/api/products*"):
            self.max_price_slider.fill(str(price))
        return self

    def sort_by(self, option: str) -> "HomePage":
        # Sorting happens in the browser, no request to wait for.
        self.sort_select.select_option(option)
        return self

    def add_first_product(self) -> "HomePage":
        with self.page.expect_response(lambda response: response.request.method == "POST" and response.url.endswith("/api/cart")):
            self.add_buttons.first.click()
        return self

    def product_card(self, name: str):
        return self.product_cards.filter(has=self.page.get_by_role("heading", name=name, exact=True))

    def open_cart(self) -> "CartPage":
        from techmart_qa.pages.cart import CartPage

        self.cart_link.click()
        return CartPage(self.page)
