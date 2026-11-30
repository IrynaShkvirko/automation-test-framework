"""Response contracts for the TechMart API.

Controllers validate every successful response against these models, so an API test
fails with a clear ValidationError when a field disappears, is renamed or changes type,
even if the test itself never looks at that field.

Field names are snake_case in Python and camelCase on the wire (productId -> product_id).
Unknown extra fields are rejected, so a new field also shows up as a contract change.
"""

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic.alias_generators import to_camel


class ApiModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid", frozen=True)


class Product(ApiModel):
    id: int
    name: str
    price: float
    category: str
    image: str
    stock: int


class CartEntry(ApiModel):
    """A cart line as stored in the session (POST/PUT/DELETE responses)."""

    product_id: int
    quantity: int


class CartLine(CartEntry):
    """A cart line joined with its product (GET /api/cart)."""

    product: Product


class Cart(ApiModel):
    items: list[CartLine]
    total: str  # the API returns money as a 2-decimal string, e.g. "159.98"


class CartChange(ApiModel):
    message: str
    cart: list[CartEntry] | None = None  # DELETE /api/cart returns only a message


class User(ApiModel):
    id: int
    email: str
    name: str


class AuthResult(ApiModel):
    message: str
    user: User


class Health(ApiModel):
    status: str
    timestamp: str


class Message(ApiModel):
    message: str


class Order(ApiModel):
    id: int
    items: list[CartEntry]
    total: str
    shipping: dict[str, str]  # echoed back exactly as sent
    date: str


class OrderResult(ApiModel):
    message: str
    order: Order


class ErrorBody(ApiModel):
    """Every 4xx/5xx response from the app has this shape."""

    error: str
