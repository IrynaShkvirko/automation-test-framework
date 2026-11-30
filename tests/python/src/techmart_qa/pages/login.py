from typing import TYPE_CHECKING

from techmart_qa.data.user import Credentials
from techmart_qa.pages.base import BasePage
from techmart_qa.pages.home import HomePage

if TYPE_CHECKING:
    from techmart_qa.pages.register import RegisterPage


class LoginPage(BasePage):
    path = "/login.html"

    def __init__(self, page):
        super().__init__(page)
        self.email = page.get_by_label("Email Address")
        self.password = page.get_by_label("Password", exact=True)
        self.submit = page.get_by_role("button", name="Login")
        self.error = page.locator("#errorMessage")
        self.sign_up_link = page.get_by_role("link", name="Sign up here")
        self.demo_credentials = page.locator(".demo-credentials")

    def login(self, user: Credentials) -> HomePage:
        self.email.fill(user.email)
        self.password.fill(user.password)
        self.submit.click()
        return HomePage(self.page)

    def sign_up(self) -> "RegisterPage":
        from techmart_qa.pages.register import RegisterPage

        self.sign_up_link.click()
        return RegisterPage(self.page)
