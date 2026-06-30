"""Cost Engine — estimate transport, food, tickets, and total trip cost."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from app.core.pipeline import CostBreakdown, PlaceCandidate
from app.utils.geo import haversine_km


TRANSPORT_RATE_PER_KM = 15  # INR for auto/cab average
FOOD_COST_PER_MEAL = 300


def estimate(
    day_plans: Dict[str, List[PlaceCandidate]],
    distance_matrix: Dict[Tuple[str, str], dict],
    budget_inr: Optional[int] = None,
) -> CostBreakdown:
    """Calculate trip cost breakdown from optimized day plans."""
    transport = 0
    tickets = 0
    food = 0
    daily: Dict[str, int] = {}

    for day_key, places in day_plans.items():
        day_transport = 200  # base daily commute
        day_tickets = 0
        day_food = FOOD_COST_PER_MEAL * 2

        for place in places:
            day_tickets += place.avg_cost_inr
            if place.category == "food":
                day_food += place.avg_cost_inr

        for i in range(len(places) - 1):
            key = (places[i].id, places[i + 1].id)
            leg = distance_matrix.get(key)
            if leg:
                day_transport += int(leg["distance_km"] * TRANSPORT_RATE_PER_KM)
            else:
                dist = haversine_km(places[i].lat, places[i].lng, places[i + 1].lat, places[i + 1].lng)
                day_transport += int(dist * TRANSPORT_RATE_PER_KM)

        daily[day_key] = day_transport + day_tickets + day_food
        transport += day_transport
        tickets += day_tickets
        food += day_food

    total = transport + food + tickets
    remaining = (budget_inr - total) if budget_inr else 0

    return CostBreakdown(
        transport=transport,
        food=food,
        tickets=tickets,
        total=total,
        daily=daily,
        budget_remaining=max(0, remaining),
        within_budget=budget_inr is None or total <= budget_inr,
    )
