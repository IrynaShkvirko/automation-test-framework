from techmart_qa.api.controllers.base import BaseController
from techmart_qa.api.controllers.base import allure_step
from techmart_qa.api.http import ApiResponse
from techmart_qa.api.models import Cart
from techmart_qa.api.models import CartChange


class CartController(BaseController):
    @allure_step("[CartController] get")
    def get(self) -> ApiResponse[Cart]:
        return self._send("/api/cart", model=Cart)

    @allure_step("[CartController] add")
    def add(self, item: dict) -> ApiResponse[CartChange]:
        return self._send("/api/cart", model=CartChange, method="POST", json_body=item)

    @allure_step("[CartController] updateQuantity")
    def update_quantity(self, product_id: int | str, quantity: int) -> ApiResponse[CartChange]:
        return self._send(f"/api/cart/{product_id}", model=CartChange, method="PUT", json_body={"quantity": quantity})

    @allure_step("[CartController] remove")
    def remove(self, product_id: int | str) -> ApiResponse[CartChange]:
        return self._send(f"/api/cart/{product_id}", model=CartChange, method="DELETE")

    @allure_step("[CartController] clear")
    def clear(self) -> ApiResponse[CartChange]:
        return self._send("/api/cart", model=CartChange, method="DELETE")
