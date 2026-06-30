"""Itinerary Generator — assemble final day-wise itinerary."""

from __future__ import annotations

from typing import Dict, List, Tuple

from app.core.pipeline import CostBreakdown, PlaceCandidate, TripItinerary
from app.schemas.parsed_trip import ParsedTripRequest


def _suggest_transport(distance_km: float) -> str:
    if distance_km < 1:
        return "walking"
    if distance_km < 5:
        return "auto-rickshaw"
    return "cab"


def generate(
    parsed: ParsedTripRequest,
    day_plans: Dict[str, List[PlaceCandidate]],
    cost: CostBreakdown,
    weather: Dict[str, str],
    distance_matrix: Dict[Tuple[str, str], dict],
) -> TripItinerary:
    """Build structured day-wise itinerary from optimized plans."""
    formatted: Dict[str, List[dict]] = {}
    hour_slots = [9, 11, 14, 16, 18]

    for day_key, places in day_plans.items():
        stops: List[dict] = []
        slot_idx = 0

        for i, place in enumerate(places):
            travel = {"distance_km": 0, "duration_min": 0, "transport": "—"}
            if i > 0:
                key = (places[i - 1].id, place.id)
                leg = distance_matrix.get(key, {"distance_km": 0, "duration_min": 0})
                travel = {
                    "distance_km": leg["distance_km"],
                    "duration_min": leg["duration_min"],
                    "transport": _suggest_transport(leg["distance_km"]),
                }

            start_hour = hour_slots[min(slot_idx, len(hour_slots) - 1)]
            end_hour = start_hour + int(place.duration_hours)
            day_num = day_key.replace("day", "")
            weather_note = weather.get(day_key, "Pleasant")

            stops.append({
                "place": place.name,
                "place_id": place.id,
                "category": place.category,
                "time_slot": f"{start_hour:02d}:00-{min(end_hour, 21):02d}:00",
                "travel_from_prev": travel,
                "cost_inr": place.avg_cost_inr,
                "rating": place.rating,
                "weather_note": weather_note,
                "tags": place.tags,
            })
            slot_idx += 1

        formatted[day_key] = stops

    summary = (
        f"A {parsed.days}-day {parsed.travel_group or ''} trip to {parsed.destination} "
        f"covering {sum(len(v) for v in day_plans.values())} experiences"
    ).replace("  ", " ").strip()

    return TripItinerary(
        destination=parsed.destination,
        days=parsed.days,
        day_plans=formatted,
        cost=cost,
        weather=weather,
        summary=summary,
    )
