from typing import Self

from techmart_qa.data.checkout import CheckoutData
from techmart_qa.pages.base import BasePage


class CheckoutPage(BasePage):
    path = "/checkout.html"

    def __init__(self, page):
        super().__init__(page)
        self.first_name = page.get_by_label("First Name", exact=True)
        self.last_name = page.get_by_label("Last Name", exact=True)
        self.address = page.get_by_label("Street Address", exact=True)
        self.city = page.get_by_label("City", exact=True)
        self.state = page.get_by_label("State", exact=True)
        self.zip_code = page.get_by_label("ZIP Code", exact=True)
        self.phone = page.get_by_label("Phone Number", exact=True)
        self.card_name = page.get_by_label("Name on Card", exact=True)
        self.card_number = page.get_by_label("Card Number", exact=True)
        self.expiry = page.get_by_label("Expiration Date", exact=True)
        self.cvv = page.get_by_label("CVV", exact=True)
        self.place_order_button = page.get_by_role("button", name="Place Order")
        self.summary = page.locator(".order-summary-sidebar")
        self.order_items = page.locator(".order-item")
        self.subtotal = page.locator("#subtotal")
        self.tax = page.locator("#tax")
        self.total = page.locator("#total")
        self.confirmation = page.locator("#orderConfirmation")
        self.order_id = page.locator("#orderId")
        self.empty_cart = page.locator("#emptyCart")  # shown after the redirect to /cart.html

    def fill(self, order: CheckoutData) -> Self:
        self.fill_shipping(order)
        self.card_name.fill(order.card_name)
        self.card_number.fill(order.card_number)
        self.expiry.fill(order.expiry)
        self.cvv.fill(order.cvv)
        return self

    def fill_shipping(self, order: CheckoutData) -> Self:
        self.first_name.fill(order.first_name)
        self.last_name.fill(order.last_name)
        self.address.fill(order.address)
        self.city.fill(order.city)
        self.state.select_option(order.state)
        self.zip_code.fill(order.zip_code)
        self.phone.fill(order.phone)
        return self

    def place_order(self) -> Self:
        self.place_order_button.click()
        return self
