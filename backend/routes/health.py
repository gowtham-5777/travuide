"""
Health check endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database import get_db

router = APIRouter()

@router.get("/health")
async def health_check():
    """Basic health check."""
    return {"status": "healthy", "service": "travuide-backend"}

@router.get("/health/db")
async def database_health_check(db: AsyncSession = Depends(get_db)):
    """Database connectivity check."""
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database connection failed: {str(e)}")

@router.get("/health/external")
async def external_services_health_check():
    """Check external service availability."""
    health_status = {
        "google_maps": bool(settings.google_maps_api_key),
        "amadeus": bool(settings.amadeus_client_id and settings.amadeus_client_secret),
        "ollama": False,  # TODO: Implement Ollama health check
        "redis": False    # TODO: Implement Redis health check
    }

    return {
        "status": "partial" if not all(health_status.values()) else "healthy",
        "services": health_status
    }