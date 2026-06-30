"""Pydantic schemas for trip planning API."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


from app.schemas.parsed_trip import ParsedTripRequest


class PlanTripRequest(BaseModel):
    """Natural language trip planning request."""

    query: str = Field(..., min_length=3, max_length=2000)


class CostBreakdownSchema(BaseModel):
    transport: int = 0
    food: int = 0
    tickets: int = 0
    total: int = 0
    daily: Dict[str, int] = Field(default_factory=dict)
    budget_remaining: int = 0
    within_budget: bool = True


class TravelIntelligenceSchema(BaseModel):
    travel_style: str = "balanced"
    pace: str = "relaxed"
    budget_sensitivity: float = 0.5
    interests: Dict[str, float] = Field(default_factory=dict)
    preferred_transport: List[str] = Field(default_factory=list)


class ParsedQuerySchema(ParsedTripRequest):
    """Alias for API responses — same shape as parser output."""


class ItinerarySchema(BaseModel):
    destination: str
    days: int
    day_plans: Dict[str, List[Dict[str, Any]]]
    cost: CostBreakdownSchema
    weather: Dict[str, str] = Field(default_factory=dict)
    summary: str = ""


class PlanTripResponse(BaseModel):
    """Response from POST /plan-trip."""

    trip_id: int
    destination: str
    days: int
    budget_inr: Optional[int] = None
    travel_intelligence: TravelIntelligenceSchema
    parsed_query: ParsedQuerySchema
    itinerary: ItinerarySchema


class TripSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    destination: str
    days: int
    budget_inr: Optional[int] = None
    created_at: datetime


class TripListResponse(BaseModel):
    trips: List[TripSummary]
    total: int


class TripDetailResponse(PlanTripResponse):
    """Full trip detail including metadata."""

    original_query: str
    created_at: datetime
