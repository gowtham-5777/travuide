"""Trip model for saved travel plans."""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import relationship

from app.models.base import Base


class Trip(Base):
    """A user trip with parsed query and intelligence metadata."""

    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    destination = Column(String, nullable=False)
    budget_inr = Column(Integer, nullable=True)
    days = Column(Integer, nullable=False)
    original_query = Column(Text, nullable=False)
    parsed_query = Column(JSON, nullable=True)
    travel_intelligence = Column(JSON, nullable=True)
    selected_plan_type = Column(String, default="balanced")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="trips")
    plans = relationship("ItineraryPlan", back_populates="trip", cascade="all, delete-orphan")
