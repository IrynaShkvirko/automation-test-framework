from techmart_qa.api.controllers.base import BaseController
from techmart_qa.api.controllers.base import allure_step
from techmart_qa.api.http import ApiResponse
from techmart_qa.api.models import OrderResult


class CheckoutController(BaseController):
    @allure_step("[CheckoutController] place")
    def place(self, shipping: dict | None) -> ApiResponse[OrderResult]:
        return self._send("/api/checkout", model=OrderResult, method="POST", json_body={"shipping": shipping})
