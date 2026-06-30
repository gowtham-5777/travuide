"""
Trip planning pipeline orchestrator.

Coordinates: parser → intelligence → RAG → recommendation → external APIs
→ cost → optimizer → generator → database.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Dict, List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import NoAttractionsError, PipelineNotReadyError, TravuideError
from app.core.pipeline import PlanTripResult, TravelIntelligence, TripItinerary
from app.models.itinerary_plan import ItineraryPlan
from app.models.trip import Trip
from app.models.user import User
from app.schemas.parsed_trip import ParsedTripRequest
from app.services import (
    cost_engine,
    itinerary_generator,
    maps_service,
    optimizer,
    places_service,
    rag_engine,
    recommendation_engine,
    travel_intelligence,
    weather_service,
)
from app.services.query_parser import parse_query
from app.services.knowledge_base import SUPPORTED_DESTINATIONS


class TripOrchestrator:
    """Single entry point for the Travuide planning pipeline."""

    async def plan_trip(
        self,
        query: str,
        db: AsyncSession,
        user: Optional[User] = None,
    ) -> PlanTripResult:
        parsed = await parse_query(query)
        intelligence = travel_intelligence.infer_travel_intelligence(parsed)

        candidates = rag_engine.retrieve(parsed)
        if not candidates:
            candidates = await places_service.discover_places(
                parsed.destination, parsed.preferences
            )
        if not candidates:
            raise NoAttractionsError(
                parsed.destination,
                suggestions=SUPPORTED_DESTINATIONS[:8],
            )

        forecast = await weather_service.get_forecast(parsed.destination, parsed.days)
        ws = weather_service.weather_suitability(forecast, candidates)
        ranked = recommendation_engine.rank(candidates, parsed, intelligence, ws)
        enriched = await places_service.enrich_places(ranked)
        day_plans = optimizer.optimize(enriched, parsed.days, intelligence)

        distance_matrix = await _build_distance_matrix(day_plans)
        cost = cost_engine.estimate(day_plans, distance_matrix, parsed.budget_inr)
        itinerary = itinerary_generator.generate(
            parsed, day_plans, cost, forecast, distance_matrix
        )

        trip = await _persist_trip(db, parsed, intelligence, itinerary, user)
        return PlanTripResult(
            trip_id=trip.id,
            destination=parsed.destination,
            days=parsed.days,
            budget_inr=parsed.budget_inr,
            travel_intelligence=intelligence,
            itinerary=itinerary,
            parsed_query=parsed,
        )

    async def get_trip(self, trip_id: int, db: AsyncSession) -> PlanTripResult:
        result = await db.execute(
            select(Trip).options(selectinload(Trip.plans)).where(Trip.id == trip_id)
        )
        trip = result.scalar_one_or_none()
        if not trip or not trip.plans:
            raise PipelineNotReadyError("trip_retrieval")

        plan = next((p for p in trip.plans if p.is_selected), trip.plans[0])
        parsed = ParsedTripRequest.model_validate(trip.parsed_query)
        intel_data = trip.travel_intelligence or {}
        intelligence = TravelIntelligence(**intel_data)

        from app.core.pipeline import CostBreakdown
        cost_data = plan.cost_breakdown or {}
        itinerary = TripItinerary(
            destination=trip.destination,
            days=trip.days,
            day_plans=plan.itinerary_data.get("day_plans", plan.itinerary_data),
            cost=CostBreakdown(**cost_data) if cost_data else CostBreakdown(),
            weather=plan.weather_data or {},
            summary=plan.itinerary_data.get("summary", ""),
        )

        return PlanTripResult(
            trip_id=trip.id,
            destination=trip.destination,
            days=trip.days,
            budget_inr=trip.budget_inr,
            travel_intelligence=intelligence,
            itinerary=itinerary,
            parsed_query=parsed,
        )


async def _build_distance_matrix(
    day_plans: Dict[str, List],
) -> Dict[Tuple[str, str], dict]:
    matrix: Dict[Tuple[str, str], dict] = {}
    for places in day_plans.values():
        if len(places) >= 2:
            day_matrix = await maps_service.get_distance_matrix(places)
            matrix.update(day_matrix)
    return matrix


async def _persist_trip(
    db: AsyncSession,
    parsed: ParsedTripRequest,
    intelligence: TravelIntelligence,
    itinerary: TripItinerary,
    user: Optional[User],
) -> Trip:
    trip = Trip(
        user_id=user.id if user else None,
        destination=parsed.destination,
        budget_inr=parsed.budget_inr,
        days=parsed.days,
        original_query=parsed.raw_query,
        parsed_query=parsed.model_dump(),
        travel_intelligence=asdict(intelligence),
        selected_plan_type="balanced",
    )
    db.add(trip)
    await db.flush()

    plan = ItineraryPlan(
        trip_id=trip.id,
        plan_type="balanced",
        itinerary_data={
            "day_plans": itinerary.day_plans,
            "summary": itinerary.summary,
        },
        cost_breakdown=asdict(itinerary.cost),
        weather_data=itinerary.weather,
        is_selected=True,
    )
    db.add(plan)
    await db.commit()
    await db.refresh(trip)
    return trip
