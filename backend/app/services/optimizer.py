"""
Optimization Engine — cluster and sequence places per day.

Score = 0.4 * preference_match + 0.3 * rating + 0.2 * popularity - 0.1 * travel_time_norm
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from app.core.pipeline import PlaceCandidate, TravelIntelligence
from app.utils.geo import haversine_km, estimate_travel_minutes

MAX_HOURS_PER_DAY = 10.0


def _place_score(place: PlaceCandidate, intelligence: TravelIntelligence) -> float:
    interest = 0.3
    if intelligence.interests:
        tags = set(place.tags)
        matches = [intelligence.interests[t] for t in tags if t in intelligence.interests]
        interest = sum(matches) / len(matches) if matches else 0.3
    return (
        0.4 * interest
        + 0.3 * (place.rating / 5.0)
        + 0.2 * place.popularity
        + 0.1 * place.recommendation_score
    )


def optimize(
    ranked_places: List[PlaceCandidate],
    days: int,
    intelligence: TravelIntelligence,
) -> Dict[str, List[PlaceCandidate]]:
    """Assign places to days using greedy nearest-neighbor with score tie-break."""
    if not ranked_places:
        return {f"day{i + 1}": [] for i in range(days)}

    remaining = list(ranked_places)
    day_plans: Dict[str, List[PlaceCandidate]] = {}

    for day in range(days):
        day_key = f"day{day + 1}"
        day_places: List[PlaceCandidate] = []
        hours_used = 0.0
        current: PlaceCandidate | None = None

        while remaining and hours_used < MAX_HOURS_PER_DAY:
            if current is None:
                best = max(remaining, key=lambda p: _place_score(p, intelligence))
                day_places.append(best)
                remaining.remove(best)
                hours_used += best.duration_hours
                current = best
                continue

            best_next = None
            best_value = -1.0
            for candidate in remaining:
                if hours_used + candidate.duration_hours > MAX_HOURS_PER_DAY:
                    continue
                dist = haversine_km(current.lat, current.lng, candidate.lat, candidate.lng)
                travel_h = estimate_travel_minutes(dist) / 60
                if hours_used + travel_h + candidate.duration_hours > MAX_HOURS_PER_DAY:
                    continue
                travel_norm = min(dist / 50, 1.0)
                value = _place_score(candidate, intelligence) - 0.1 * travel_norm
                if value > best_value:
                    best_value = value
                    best_next = candidate

            if best_next is None:
                break

            day_places.append(best_next)
            remaining.remove(best_next)
            hours_used += best_next.duration_hours + estimate_travel_minutes(
                haversine_km(current.lat, current.lng, best_next.lat, best_next.lng)
            ) / 60
            current = best_next

        day_plans[day_key] = day_places

    return day_plans
