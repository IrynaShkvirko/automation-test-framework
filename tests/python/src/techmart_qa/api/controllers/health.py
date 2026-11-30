from techmart_qa.api.controllers.base import BaseController
from techmart_qa.api.controllers.base import allure_step
from techmart_qa.api.http import ApiResponse
from techmart_qa.api.models import Health


class HealthController(BaseController):
    @allure_step("[HealthController] check")
    def check(self) -> ApiResponse[Health]:
        return self._send("/api/health", model=Health)
