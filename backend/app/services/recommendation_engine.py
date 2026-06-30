"""
Recommendation Engine — rank RAG candidates before optimization.

Score = 0.35 * interest_match + 0.25 * rating + 0.20 * popularity
      + 0.10 * weather_suitability + 0.10 * budget_fit
"""

from __future__ import annotations

from typing import List, Optional

from app.core.pipeline import PlaceCandidate, TravelIntelligence
from app.schemas.parsed_trip import ParsedTripRequest


def _interest_match(place: PlaceCandidate, intelligence: TravelIntelligence) -> float:
    if not intelligence.interests:
        return 0.5
    tags = set(place.tags)
    matches = [intelligence.interests[t] for t in tags if t in intelligence.interests]
    if matches:
        return sum(matches) / len(matches)
    return 0.3


def _budget_fit(place: PlaceCandidate, budget_inr: Optional[int], days: int) -> float:
    if not budget_inr:
        return 0.7
    daily_budget = budget_inr / max(days, 1)
    if place.avg_cost_inr <= daily_budget * 0.3:
        return 1.0
    if place.avg_cost_inr <= daily_budget * 0.5:
        return 0.7
    return 0.3


def rank(
    candidates: List[PlaceCandidate],
    parsed: ParsedTripRequest,
    intelligence: TravelIntelligence,
    weather_suitability: Optional[dict[str, float]] = None,
    top_n: int = 15,
) -> List[PlaceCandidate]:
    """Score and rank candidate places."""
    weather_suitability = weather_suitability or {}
    ranked: List[PlaceCandidate] = []

    for place in candidates:
        ws = weather_suitability.get(place.id, 1.0)
        place.weather_suitability = ws
        score = (
            0.35 * _interest_match(place, intelligence)
            + 0.25 * (place.rating / 5.0)
            + 0.20 * place.popularity
            + 0.10 * ws
            + 0.10 * _budget_fit(place, parsed.budget_inr, parsed.days)
        )
        place.recommendation_score = round(score, 4)
        ranked.append(place)

    ranked.sort(key=lambda p: p.recommendation_score, reverse=True)
    return ranked[:top_n]
