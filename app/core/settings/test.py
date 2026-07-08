import logging

from pydantic_settings import SettingsConfigDict

from app.core.settings.base import BaseAppSettings, _COMMON_CONFIG


class TestAppSettings(BaseAppSettings):
    model_config = SettingsConfigDict(env_file=".env.test", **_COMMON_CONFIG)

    debug: bool = True
    logging_level: int = logging.DEBUG

    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/chatbot_whatsapp_test"
    redis_url: str = "redis://localhost:6379/1"

    whatsapp_token: str = "test_token"
    whatsapp_phone_number_id: str = "000000000000000"
    whatsapp_verify_token: str = "test_verify_token"
