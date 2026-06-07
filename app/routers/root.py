from datetime import UTC, datetime

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.config import settings
from app.models import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/")
async def read_root() -> JSONResponse:
    return JSONResponse(
        {"message": "Hello, World!"}
    )


@router.get("/health", response_model=HealthResponse, summary="Health check")
async def health() -> HealthResponse:
    """Liveness probe — Cloud Run / load balancers hit this endpoint."""

    return HealthResponse(
        status="ok",
        version=settings.app_version,
        timestamp=datetime.now(UTC),
    )
