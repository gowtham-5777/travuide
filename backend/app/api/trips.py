"""Trip planning API routes."""

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_optional_user, get_trip_for_user, get_trip_orchestrator
from app.core.exceptions import NoAttractionsError, PipelineNotReadyError, TravuideError
from app.core.pipeline import PlanTripResult
from app.database import get_db
from app.models.trip import Trip
from app.models.user import User
from app.schemas.trip import (
    CostBreakdownSchema,
    ItinerarySchema,
    ParsedQuerySchema,
    PlanTripRequest,
    PlanTripResponse,
    TravelIntelligenceSchema,
    TripDetailResponse,
    TripListResponse,
    TripSummary,
)
from app.services.trip_orchestrator import TripOrchestrator

router = APIRouter()


def _result_to_response(result: PlanTripResult) -> PlanTripResponse:
    """Convert pipeline result dataclass to API response."""
    return PlanTripResponse(
        trip_id=result.trip_id,
        destination=result.destination,
        days=result.days,
        budget_inr=result.budget_inr,
        travel_intelligence=TravelIntelligenceSchema(**asdict(result.travel_intelligence)),
        parsed_query=ParsedQuerySchema.model_validate(result.parsed_query.model_dump()),
        itinerary=ItinerarySchema(
            destination=result.itinerary.destination,
            days=result.itinerary.days,
            day_plans=result.itinerary.day_plans,
            cost=CostBreakdownSchema(**asdict(result.itinerary.cost)),
            weather=result.itinerary.weather,
            summary=result.itinerary.summary,
        ),
    )


@router.post("/plan-trip", response_model=PlanTripResponse, status_code=status.HTTP_201_CREATED)
async def plan_trip(
    body: PlanTripRequest,
    db: AsyncSession = Depends(get_db),
    user: User | None = Depends(get_optional_user),
    orchestrator: TripOrchestrator = Depends(get_trip_orchestrator),
) -> PlanTripResponse:
    """Run the AI travel planning pipeline for a natural language query."""
    try:
        result = await orchestrator.plan_trip(body.query, db, user)
        return _result_to_response(result)
    except PipelineNotReadyError as exc:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail={"message": exc.message, "stage": exc.stage, "code": exc.code},
        ) from exc
    except TravuideError as exc:
        detail: dict | str = exc.message
        if exc.code == "NO_ATTRACTIONS" or isinstance(exc, NoAttractionsError):
            detail = {
                "message": exc.message,
                "code": exc.code,
                "suggestions": exc.suggestions,
            }
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=detail
        ) from exc


@router.get("/trip/{trip_id}", response_model=TripDetailResponse)
async def get_trip(
    trip: Trip = Depends(get_trip_for_user),
) -> TripDetailResponse:
    """Retrieve a saved trip with its itinerary."""
    if not trip.plans:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Itinerary not found")

    plan = next((p for p in trip.plans if p.is_selected), trip.plans[0])
    parsed_raw = trip.parsed_query or {}
    if "constraints" not in parsed_raw:
        parsed_raw.setdefault("constraints", {"budget_specified": False, "days_specified": False})
    if "metadata" not in parsed_raw:
        parsed_raw.setdefault("metadata", {"parser_version": "1.0", "source": "db"})
    parsed_raw.setdefault("raw_query", trip.original_query)
    parsed_raw.setdefault("destination", trip.destination)
    parsed_raw.setdefault("days", trip.days)
    parsed_raw.setdefault("budget_inr", trip.budget_inr)
    intelligence = trip.travel_intelligence or {}

    return TripDetailResponse(
        trip_id=trip.id,
        destination=trip.destination,
        days=trip.days,
        budget_inr=trip.budget_inr,
        original_query=trip.original_query,
        created_at=trip.created_at,
        travel_intelligence=TravelIntelligenceSchema(**intelligence),
        parsed_query=ParsedQuerySchema.model_validate(parsed_raw),
        itinerary=ItinerarySchema(
            destination=trip.destination,
            days=trip.days,
            day_plans=plan.itinerary_data.get("day_plans", plan.itinerary_data),
            cost=CostBreakdownSchema(**(plan.cost_breakdown or {})),
            weather=plan.weather_data or {},
            summary=plan.itinerary_data.get("summary", ""),
        ),
    )


@router.get("/trips", response_model=TripListResponse)
async def list_trips(
    db: AsyncSession = Depends(get_db),
    user: User | None = Depends(get_optional_user),
    limit: int = 20,
    offset: int = 0,
) -> TripListResponse:
    """List trips for the authenticated user."""
    if not user:
        return TripListResponse(trips=[], total=0)

    count_result = await db.execute(
        select(func.count()).select_from(Trip).where(Trip.user_id == user.id)
    )
    total = count_result.scalar() or 0

    result = await db.execute(
        select(Trip)
        .where(Trip.user_id == user.id)
        .order_by(Trip.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    trips = result.scalars().all()

    return TripListResponse(
        trips=[TripSummary.model_validate(t) for t in trips],
        total=total,
    )
