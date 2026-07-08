import logging

from pydantic_settings import SettingsConfigDict

from app.core.settings.base import BaseAppSettings, _COMMON_CONFIG


class DevAppSettings(BaseAppSettings):
    model_config = SettingsConfigDict(env_file=".env.development", **_COMMON_CONFIG)

    debug: bool = True
    app_name: str = "[DEV] WhatsApp Chatbot"
    logging_level: int = logging.DEBUG

    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/chatbot_whatsapp_dev"
    redis_url: str = "redis://localhost:6379/0"

    whatsapp_token: str = ""
    whatsapp_phone_number_id: str = ""
    whatsapp_verify_token: str = "dev_verify_token"
