import logging

from pydantic_settings import SettingsConfigDict

from app.core.settings.base import BaseAppSettings, _COMMON_CONFIG


class ProductionAppSettings(BaseAppSettings):
    model_config = SettingsConfigDict(env_file=".env.production", **_COMMON_CONFIG)

    debug: bool = False
    logging_level: int = logging.WARNING
