"""
Travel Intelligence Engine — infer travel attributes from parsed query.

Sits immediately after query parsing. Uses rule-based inference (no LLM)
so it is fast, deterministic, and testable.
"""

from __future__ import annotations

from typing import Dict, List

from app.core.pipeline import TravelIntelligence
from app.schemas.parsed_trip import ParsedTripRequest

PREFERENCE_WEIGHTS: Dict[str, float] = {
    "beaches": 0.9,
    "nightlife": 0.8,
    "food": 0.85,
    "culture": 0.8,
    "adventure": 0.85,
    "shopping": 0.6,
    "nature": 0.7,
    "spiritual": 0.75,
}

TRIP_TYPE_STYLE: Dict[str, str] = {
    "adventure": "adventure",
    "leisure": "relaxed",
    "cultural": "cultural",
    "religious": "spiritual",
    "family": "family",
    "luxury": "premium",
    "budget": "budget",
    "romantic": "romantic",
}

PACE_MAP: Dict[str, str] = {
    "adventure": "active",
    "leisure": "relaxed",
    "cultural": "moderate",
    "religious": "moderate",
    "family": "relaxed",
    "luxury": "relaxed",
    "budget": "moderate",
    "romantic": "relaxed",
}

TRANSPORT_BY_GROUP: Dict[str, List[str]] = {
    "solo": ["metro", "auto", "cab"],
    "couple": ["cab", "auto"],
    "family": ["cab", "metro"],
    "friends": ["cab", "auto"],
    "business": ["cab", "metro"],
}


def infer_travel_intelligence(parsed: ParsedTripRequest) -> TravelIntelligence:
    """Derive travel intelligence from a ParsedTripRequest."""
    interests: Dict[str, float] = {}

    for pref in parsed.preferences:
        interests[pref] = PREFERENCE_WEIGHTS.get(pref, 0.7)

    if parsed.trip_type == "religious" and "spiritual" not in interests:
        interests["spiritual"] = 0.9
    if parsed.trip_type == "cultural" and "culture" not in interests:
        interests["culture"] = 0.85
    if parsed.trip_type == "adventure" and "adventure" not in interests:
        interests["adventure"] = 0.9

    if not interests:
        interests = {"culture": 0.5, "food": 0.5}

    travel_style = TRIP_TYPE_STYLE.get(parsed.trip_type or "", "balanced")
    pace = PACE_MAP.get(parsed.trip_type or "", "relaxed")

    if parsed.travel_group == "family":
        pace = "relaxed"
    elif parsed.travel_group == "solo" and parsed.trip_type == "adventure":
        pace = "active"

    budget_sensitivity = 0.5
    if parsed.constraints.budget_specified and parsed.budget_inr:
        if parsed.budget_inr < 8000:
            budget_sensitivity = 0.9
        elif parsed.budget_inr < 20000:
            budget_sensitivity = 0.7
        else:
            budget_sensitivity = 0.4
    if parsed.trip_type == "budget":
        budget_sensitivity = max(budget_sensitivity, 0.85)
    if parsed.trip_type == "luxury":
        budget_sensitivity = 0.2

    preferred_transport = TRANSPORT_BY_GROUP.get(
        parsed.travel_group or "",
        ["auto", "cab", "metro"],
    )

    return TravelIntelligence(
        travel_style=travel_style,
        pace=pace,
        budget_sensitivity=round(budget_sensitivity, 2),
        interests=interests,
        preferred_transport=preferred_transport,
    )
