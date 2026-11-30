"""Runtime settings. Override with environment variables or a .env file (see .env.example)."""

from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    base_url: str = "http://localhost:3000"


settings = Settings()
