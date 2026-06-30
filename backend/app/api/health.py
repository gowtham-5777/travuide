"""Health check endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import settings
from app.database import get_db

router = APIRouter()


@router.get("/health")
async def health_check() -> dict:
    return {"status": "healthy", "service": "travuide-backend"}


@router.get("/health/db")
async def database_health_check(db: AsyncSession = Depends(get_db)) -> dict:
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Database connection failed: {exc}") from exc


@router.get("/health/external")
async def external_services_health_check() -> dict:
    services = {
        "google_maps": bool(settings.google_maps_api_key),
        "openweather": bool(settings.openweather_api_key),
        "openai": bool(settings.openai_api_key),
    }
    return {
        "status": "healthy" if all(services.values()) else "partial",
        "services": services,
    }
