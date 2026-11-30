import pytest

from techmart_qa.api.http import ApiError
from techmart_qa.data.user import DEMO_EMAIL
from techmart_qa.data.user import login_body
from techmart_qa.data.user import register_body


def test_login_succeeds_for_the_demo_user(client):
    response = client.auth.login(login_body())

    assert response.status_code == 200
    assert response.body.message == "Login successful"
    assert response.body.user.email == DEMO_EMAIL


def test_login_rejects_unknown_credentials(client):
    with pytest.raises(ApiError) as caught:
        client.auth.login(login_body("wrong@email.com", "wrongpassword"))

    assert caught.value.status_code == 401
    assert caught.value.error == "Invalid credentials"


def test_login_requires_email_and_password(client):
    with pytest.raises(ApiError) as caught:
        client.auth.login({})

    assert caught.value.status_code == 400
    assert caught.value.error == "Email and password required"


def test_register_creates_a_user(client):
    user = register_body()

    response = client.auth.register(user)

    assert response.status_code == 201
    assert response.body.message == "Registration successful"
    assert response.body.user.email == user["email"]


def test_registered_user_can_log_in(client):
    user = register_body()
    client.auth.register(user)

    response = client.auth.login(login_body(user["email"], user["password"]))

    assert response.body.user.email == user["email"]
    assert response.body.user.name == user["name"]


@pytest.mark.parametrize("missing", ["name", "email", "password"])
def test_register_requires_every_field(client, missing):
    with pytest.raises(ApiError) as caught:
        client.auth.register(register_body(**{missing: ""}))

    assert caught.value.status_code == 400
    assert caught.value.error == "All fields required"


def test_register_rejects_a_duplicate_email(client):
    with pytest.raises(ApiError) as caught:
        client.auth.register(register_body(email=DEMO_EMAIL))

    assert caught.value.status_code == 400
    assert caught.value.error == "Email already registered"


def test_login_starts_a_session(client):
    client.auth.login(login_body())

    response = client.auth.current_user()

    assert response.body.email == DEMO_EMAIL


def test_current_user_requires_a_login(client):
    with pytest.raises(ApiError) as caught:
        client.auth.current_user()

    assert caught.value.status_code == 401
    assert caught.value.error == "Not logged in"


def test_logout_ends_the_session(client):
    client.auth.login(login_body())

    response = client.auth.logout()

    assert response.body.message == "Logged out"
    with pytest.raises(ApiError) as caught:
        client.auth.current_user()
    assert caught.value.status_code == 401
