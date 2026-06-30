"""
Itinerary management routes.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from database import get_db
from schemas import ItineraryCreate, ItineraryResponse

router = APIRouter()

@router.post("/", response_model=ItineraryResponse)
async def create_itinerary(itinerary: ItineraryCreate, db: AsyncSession = Depends(get_db)):
    """Create and save a new itinerary."""
    # placeholder implementation: echo data back with fake id
    return ItineraryResponse(id="fake-id", title=itinerary.title, description=itinerary.description)

@router.get("/", response_model=List[ItineraryResponse])
async def get_user_itineraries(db: AsyncSession = Depends(get_db)):
    """Get user's saved itineraries."""
    # placeholder: return empty list for now
    return []

@router.get("/{itinerary_id}", response_model=ItineraryResponse)
async def get_itinerary(itinerary_id: str, db: AsyncSession = Depends(get_db)):
    """Retrieve a single itinerary by id."""
    # placeholder: return dummy item for known id
    if itinerary_id == "fake-id":
        return ItineraryResponse(id="fake-id", title="Sample trip", description="This is a sample itinerary.")
    raise HTTPException(status_code=404, detail="Itinerary not found")