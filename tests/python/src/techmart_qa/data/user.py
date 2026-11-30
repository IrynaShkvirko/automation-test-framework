"""User test data: raw API payloads and UI values for login and registration."""

import time
from dataclasses import dataclass
from dataclasses import field
from dataclasses import replace

DEMO_EMAIL = "demo@techmart.com"
DEMO_PASSWORD = "demo123"


def _unique_email() -> str:
    return f"test{time.time_ns()}@example.com"


# --- API payloads -----------------------------------------------------------


def login_body(email: str = DEMO_EMAIL, password: str = DEMO_PASSWORD) -> dict:
    return {"email": email, "password": password}


def register_body(**overrides) -> dict:
    body = {
        "name": "Test User",
        "email": _unique_email(),
        "password": "password123",
    }
    body.update(overrides)
    return body


# --- UI: login and registration ----------------------------------------------
#
# Start from a named value and change only what the test is about:
#     replace(new_user(), password="short", confirm_password="short")


@dataclass(frozen=True)
class Credentials:
    email: str = DEMO_EMAIL
    password: str = DEMO_PASSWORD


@dataclass(frozen=True)
class Registration:
    name: str = "New User"
    email: str = field(default_factory=_unique_email)
    password: str = "password123"
    confirm_password: str = "password123"


def demo_user() -> Credentials:
    return Credentials()


def invalid_user() -> Credentials:
    return Credentials(email="wrong@email.com", password="wrongpassword")


def new_user() -> Registration:
    return Registration()


def mismatched_user() -> Registration:
    return replace(new_user(), confirm_password="different123")


def duplicate_user() -> Registration:
    return replace(new_user(), name="Another User", email=DEMO_EMAIL)
