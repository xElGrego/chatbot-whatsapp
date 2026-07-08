import logging

from pydantic_settings import BaseSettings, SettingsConfigDict


class AppEnvTypes:
    production = "production"
    development = "development"
    test = "test"


_COMMON_CONFIG = dict(
    env_file_encoding="utf-8",
    case_sensitive=False,
    extra="ignore",
)


class BaseAppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", **_COMMON_CONFIG)

    app_env: str = AppEnvTypes.development
    app_name: str = "WhatsApp Chatbot"
    app_version: str = "0.1.0"
    debug: bool = False
    logging_level: int = logging.INFO

    database_url: str
    redis_url: str = "redis://localhost:6379/0"

    whatsapp_token: str
    whatsapp_phone_number_id: str
    whatsapp_verify_token: str
