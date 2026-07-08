from app.api.routes import health
from fastapi import APIRouter

from app.api.routes import users

# Versionamiento: todas las rutas de negocio bajo /api/v1
api_v1 = APIRouter(prefix="/api/v1")
api_v1.include_router(users.router)

# Health fuera del prefijo versionado para monitoreo
health_router = APIRouter()
health_router.include_router(health.router)
