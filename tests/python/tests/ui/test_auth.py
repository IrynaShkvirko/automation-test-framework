"""Login, logout and registration flows."""

import re

import pytest
from playwright.sync_api import expect

from techmart_qa.api.http import ApiError
from techmart_qa.data.user import DEMO_EMAIL
from techmart_qa.data.user import DEMO_PASSWORD
from techmart_qa.data.user import demo_user
from techmart_qa.data.user import duplicate_user
from techmart_qa.data.user import invalid_user
from techmart_qa.data.user import mismatched_user
from techmart_qa.data.user import new_user

# --- Login --------------------------------------------------------------------


def test_shows_the_login_form(login):
    expect(login.heading).to_have_text("Login to TechMart")
    expect(login.email).to_be_editable()
    expect(login.password).to_be_editable()
    expect(login.submit).to_be_enabled()


def test_rejects_invalid_credentials(login, page):
    login.login(invalid_user())

    expect(login.error).to_be_visible()
    expect(login.error).to_contain_text("Invalid credentials")
    expect(page).to_have_url(re.compile(r"/login.html$"))


@pytest.mark.smoke
def test_logs_in_the_demo_user(login, page):
    home = login.login(demo_user())

    expect(login.toast).to_contain_text("Login successful")
    expect(page).to_have_url(re.compile(r"/$"))
    expect(home.auth_area).to_contain_text("Hi, Demo User")


def test_requires_credentials(login):
    login.submit.click()

    assert login.is_invalid(login.email)
    assert login.is_invalid(login.password)


def test_links_to_registration(login):
    register = login.sign_up()

    expect(register.page).to_have_url(re.compile(r"/register.html$"))
    expect(register.heading).to_have_text("Create Your Account")


def test_shows_demo_credentials(login):
    expect(login.demo_credentials).to_be_visible()
    expect(login.demo_credentials).to_contain_text(DEMO_EMAIL)
    expect(login.demo_credentials).to_contain_text(DEMO_PASSWORD)


def test_logs_out(login, page):
    home = login.login(demo_user())
    page.wait_for_url(re.compile(r"/$"))
    home.logout_button.click()

    expect(home.login_link).to_be_visible()
    expect(home.auth_area).not_to_contain_text("Hi, Demo User")


def test_ui_login_and_server_session_agree(login, page, shop):
    # The UI keeps the user in localStorage; the server keeps a session. Both must change together.
    home = login.login(demo_user())
    expect(home.auth_area).to_contain_text("Hi, Demo User")

    assert shop.auth.current_user().body.email == DEMO_EMAIL

    home.logout_button.click()
    expect(home.login_link).to_be_visible()

    with pytest.raises(ApiError) as caught:
        shop.auth.current_user()
    assert caught.value.status_code == 401


# --- Registration -------------------------------------------------------------


def test_shows_the_registration_form(register):
    expect(register.heading).to_have_text("Create Your Account")
    expect(register.name).to_be_editable()
    expect(register.email).to_be_editable()
    expect(register.password).to_be_editable()
    expect(register.confirm_password).to_be_editable()
    expect(register.submit).to_be_enabled()


def test_rejects_mismatched_passwords(register):
    register.register(mismatched_user())

    expect(register.error).to_be_visible()
    expect(register.error).to_contain_text("Passwords do not match")


def test_registers_a_new_user(register, page):
    user = new_user()
    home = register.register(user)

    expect(register.toast).to_contain_text("Account created")
    expect(page).to_have_url(re.compile(r"/$"))
    expect(home.auth_area).to_contain_text(f"Hi, {user.name}")


def test_links_to_login(register):
    login = register.go_to_login()

    expect(login.page).to_have_url(re.compile(r"/login.html$"))
    expect(login.heading).to_have_text("Login to TechMart")


def test_requires_every_registration_field(register, page):
    register.submit_with_only_email("test@example.com")

    assert not register.is_invalid(register.email)
    assert register.is_invalid(register.name)
    assert register.is_invalid(register.password)
    assert register.is_invalid(register.confirm_password)
    expect(page).to_have_url(re.compile(r"/register.html$"))


def test_rejects_a_duplicate_email(register):
    register.register(duplicate_user())

    expect(register.error).to_be_visible()
    expect(register.error).to_contain_text("Email already registered")
