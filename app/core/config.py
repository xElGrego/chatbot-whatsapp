import os
from functools import lru_cache

from app.core.settings.base import AppEnvTypes, BaseAppSettings


@lru_cache
def get_app_settings() -> BaseAppSettings:
    env = os.getenv("APP_ENV", AppEnvTypes.development)

    if env == AppEnvTypes.production:
        from app.core.settings.production import ProductionAppSettings
        return ProductionAppSettings()

    if env == AppEnvTypes.test:
        from app.core.settings.test import TestAppSettings
        return TestAppSettings()

    from app.core.settings.development import DevAppSettings
    return DevAppSettings()
