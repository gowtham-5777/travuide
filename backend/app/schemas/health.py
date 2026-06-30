"""Health check schemas."""

from typing import Dict, Optional

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    service: Optional[str] = None
    database: Optional[str] = None
    services: Optional[Dict[str, bool]] = None
