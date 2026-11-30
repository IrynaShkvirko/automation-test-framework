from functools import wraps

import allure
from playwright.sync_api import APIRequestContext
from pydantic import TypeAdapter

from techmart_qa.api.http import ApiResponse
from techmart_qa.api.http import send


def allure_step(message: str):
    """Wrap a controller call in a named Allure step.

    Request and response bodies are attached once, by the transport (http.send),
    so the step only names the business action.
    """

    def decorate(method):
        @wraps(method)
        def wrapper(self, *args, **kwargs):
            with allure.step(message):
                return method(self, *args, **kwargs)

        return wrapper

    return decorate


class BaseController:
    def __init__(self, context: APIRequestContext):
        self._context = context

    def _send(
        self,
        url: str,
        *,
        model: type | None = None,
        method: str = "GET",
        params: dict | None = None,
        json_body: object = None,
    ) -> ApiResponse:
        response = send(self._context, url, method=method, params=params, json_body=json_body)
        if model is not None:
            # Contract check: raises pydantic.ValidationError if the body does not match.
            response.body = TypeAdapter(model).validate_python(response.body)
        return response
