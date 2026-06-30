"""
Typed contracts for the Travuide planning pipeline.

Each stage reads and produces these dataclasses, keeping services decoupled
and independently testable.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from app.schemas.parsed_trip import ParsedTripRequest

# Backward-compatible alias — parser output is the pipeline entry contract.
ParsedQuery = ParsedTripRequest


@dataclass
class TravelIntelligence:
    """Inferred travel attributes from query + optional user profile."""

    travel_style: str = "balanced"
    pace: str = "relaxed"
    budget_sensitivity: float = 0.5
    interests: Dict[str, float] = field(default_factory=dict)
    preferred_transport: List[str] = field(default_factory=list)


@dataclass
class PlaceCandidate:
    """A candidate attraction with scoring metadata."""

    id: str
    name: str
    city: str
    category: str
    lat: float
    lng: float
    rating: float = 0.0
    popularity: float = 0.0
    avg_cost_inr: int = 0
    duration_hours: float = 2.0
    tags: List[str] = field(default_factory=list)
    recommendation_score: float = 0.0
    weather_suitability: float = 1.0


@dataclass
class CostBreakdown:
    """Trip cost estimate from the cost engine."""

    transport: int = 0
    food: int = 0
    tickets: int = 0
    total: int = 0
    daily: Dict[str, int] = field(default_factory=dict)
    budget_remaining: int = 0
    within_budget: bool = True


@dataclass
class TripItinerary:
    """Final day-wise itinerary."""

    destination: str
    days: int
    day_plans: Dict[str, List[Dict[str, Any]]]
    cost: CostBreakdown
    weather: Dict[str, str] = field(default_factory=dict)
    summary: str = ""


@dataclass
class PlanTripResult:
    """Complete response from the planning pipeline."""

    trip_id: int
    destination: str
    days: int
    budget_inr: Optional[int]
    travel_intelligence: TravelIntelligence
    itinerary: TripItinerary
    parsed_query: ParsedTripRequest
