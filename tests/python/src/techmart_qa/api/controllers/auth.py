from techmart_qa.api.controllers.base import BaseController
from techmart_qa.api.controllers.base import allure_step
from techmart_qa.api.http import ApiResponse
from techmart_qa.api.models import AuthResult
from techmart_qa.api.models import Message
from techmart_qa.api.models import User


class AuthController(BaseController):
    @allure_step("[AuthController] login")
    def login(self, credentials: dict) -> ApiResponse[AuthResult]:
        return self._send("/api/login", model=AuthResult, method="POST", json_body=credentials)

    @allure_step("[AuthController] register")
    def register(self, user: dict) -> ApiResponse[AuthResult]:
        return self._send("/api/register", model=AuthResult, method="POST", json_body=user)

    @allure_step("[AuthController] logout")
    def logout(self) -> ApiResponse[Message]:
        return self._send("/api/logout", model=Message, method="POST")

    @allure_step("[AuthController] currentUser")
    def current_user(self) -> ApiResponse[User]:
        return self._send("/api/user", model=User)
