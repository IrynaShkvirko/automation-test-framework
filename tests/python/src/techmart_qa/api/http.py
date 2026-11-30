"""HTTP transport: one place that sends a request, decodes the body and reports it to Allure."""

import json
from dataclasses import dataclass
from typing import Generic
from typing import TypeVar

import allure
from playwright.sync_api import APIRequestContext

from techmart_qa.api.models import ErrorBody

T = TypeVar("T")


@dataclass
class ApiResponse(Generic[T]):  # noqa: UP046 — class ApiResponse[T] is rejected by type checkers on Python < 3.12
    status_code: int
    headers: dict[str, str]
    body: T


class ApiError(Exception):
    """A 4xx/5xx response. `error` is the app's message; the body must match ErrorBody."""

    def __init__(self, status_code: int, method: str, url: str, body: object):
        super().__init__(f"[{method}] {url} => {status_code} {body}")
        self.status_code = status_code
        self.body = body
        # Contract check for error responses: raises pydantic.ValidationError if the shape changes.
        self.error: str = ErrorBody.model_validate(body).error


def send(
    context: APIRequestContext,
    url: str,
    *,
    method: str = "GET",
    params: dict | None = None,
    json_body: object = None,
) -> ApiResponse:
    method = method.upper()
    options: dict = {"method": method}
    if params is not None:
        options["params"] = params
    if json_body is not None:
        options["data"] = json_body

    response = context.fetch(url, **options)
    raw = response.body()
    content_type = response.headers.get("content-type", "")
    if raw and "json" in content_type:
        body = json.loads(raw)
    elif raw:
        body = raw.decode("utf-8", errors="replace")
    else:
        body = None
    _attach(method, url, response.status, json_body, body)
    # 4xx/5xx are errors, not return values: negative tests use pytest.raises(ApiError).
    if response.status >= 400:
        raise ApiError(response.status, method, response.url, body)
    return ApiResponse(response.status, response.headers, body)


def _attach(method: str, url: str, status_code: int, json_body: object, body: object) -> None:
    # The only place request/response bodies are attached; controller steps just name the action.
    with allure.step(f"[{status_code}] {method} {url}"):
        if json_body is not None:
            allure.attach(
                json.dumps(json_body, indent=2),
                name="JSON REQUEST BODY",
                attachment_type=allure.attachment_type.JSON,
            )
        if isinstance(body, (dict, list)):
            allure.attach(
                json.dumps(body, indent=2),
                name="JSON RESPONSE BODY",
                attachment_type=allure.attachment_type.JSON,
            )
        elif body is not None:
            allure.attach(str(body), name="RESPONSE BODY", attachment_type=allure.attachment_type.TEXT)
