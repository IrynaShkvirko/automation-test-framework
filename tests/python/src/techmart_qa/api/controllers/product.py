from techmart_qa.api.controllers.base import BaseController
from techmart_qa.api.controllers.base import allure_step
from techmart_qa.api.http import ApiResponse
from techmart_qa.api.models import Product


class ProductController(BaseController):
    @allure_step("[ProductController] list")
    def list(
        self,
        *,
        category: str | None = None,
        search: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
    ) -> ApiResponse[list[Product]]:
        query = {"category": category, "search": search, "minPrice": min_price, "maxPrice": max_price}
        params = {key: value for key, value in query.items() if value is not None}
        return self._send("/api/products", model=list[Product], params=params or None)

    @allure_step("[ProductController] getById")
    def get_by_id(self, product_id: int | str) -> ApiResponse[Product]:
        return self._send(f"/api/products/{product_id}", model=Product)
