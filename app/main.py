from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.settings import get_settings
from app.domain.exceptions import DomainValidationError
from app.api.router import api_v1, health_router

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.exception_handler(DomainValidationError)
async def domain_validation_handler(request: Request, exc: DomainValidationError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


app.include_router(health_router)
app.include_router(api_v1)
