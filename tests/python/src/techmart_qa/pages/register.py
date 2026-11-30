from typing import TYPE_CHECKING
from typing import Self

from techmart_qa.data.user import Registration
from techmart_qa.pages.base import BasePage
from techmart_qa.pages.home import HomePage

if TYPE_CHECKING:
    from techmart_qa.pages.login import LoginPage


class RegisterPage(BasePage):
    path = "/register.html"

    def __init__(self, page):
        super().__init__(page)
        self.name = page.get_by_label("Full Name")
        self.email = page.get_by_label("Email Address")
        self.password = page.get_by_label("Password", exact=True)
        self.confirm_password = page.get_by_label("Confirm Password")
        self.submit = page.get_by_role("button", name="Create Account")
        self.error = page.locator("#errorMessage")
        self.login_link = page.get_by_role("link", name="Login here")

    def register(self, user: Registration) -> HomePage:
        self.name.fill(user.name)
        self.email.fill(user.email)
        self.password.fill(user.password)
        self.confirm_password.fill(user.confirm_password)
        self.submit.click()
        return HomePage(self.page)

    def submit_with_only_email(self, email: str) -> Self:
        self.email.fill(email)
        self.submit.click()
        return self

    def go_to_login(self) -> "LoginPage":
        from techmart_qa.pages.login import LoginPage

        self.login_link.click()
        return LoginPage(self.page)
