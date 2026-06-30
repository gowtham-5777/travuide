"""Itinerary plan model — one row per plan variant (P0: balanced only)."""

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, JSON, String, func
from sqlalchemy.orm import relationship

from app.models.base import Base


class ItineraryPlan(Base):
    """Stored itinerary variant for a trip."""

    __tablename__ = "itinerary_plans"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False)
    plan_type = Column(String, nullable=False, default="balanced")
    itinerary_data = Column(JSON, nullable=False)
    cost_breakdown = Column(JSON, nullable=True)
    weather_data = Column(JSON, nullable=True)
    is_selected = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    trip = relationship("Trip", back_populates="plans")
