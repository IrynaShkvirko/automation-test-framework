from playwright.sync_api import APIRequestContext
from playwright.sync_api import Playwright

from techmart_qa.api.controllers.auth import AuthController
from techmart_qa.api.controllers.cart import CartController
from techmart_qa.api.controllers.checkout import CheckoutController
from techmart_qa.api.controllers.health import HealthController
from techmart_qa.api.controllers.product import ProductController
from techmart_qa.config import settings


class ApiClient:
    def __init__(self, context: APIRequestContext, *, owns_context: bool):
        self._context = context
        self._owns_context = owns_context
        self.products = ProductController(context)
        self.cart = CartController(context)
        self.checkout = CheckoutController(context)
        self.auth = AuthController(context)
        self.health = HealthController(context)

    def close(self) -> None:
        if self._owns_context:
            self._context.dispose()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    @classmethod
    def open(cls, playwright: Playwright) -> "ApiClient":
        context = playwright.request.new_context(base_url=settings.base_url)
        return cls(context, owns_context=True)

    @classmethod
    def bound(cls, context: APIRequestContext) -> "ApiClient":
        # Browser storage and this context share cookies, so UI setup hits the same cart.
        return cls(context, owns_context=False)
