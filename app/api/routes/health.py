from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: str
    version: str


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    from app.core.settings import get_settings
    settings = get_settings()
    return HealthResponse(status="ok", version=settings.app_version)
