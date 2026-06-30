"""Parser output schemas — foundation contract for the planning pipeline."""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

PARSER_VERSION = "1.0"

TripType = Literal[
    "adventure",
    "leisure",
    "cultural",
    "religious",
    "family",
    "luxury",
    "budget",
    "romantic",
]

TravelGroup = Literal[
    "solo",
    "couple",
    "family",
    "friends",
    "business",
]

VALID_TRIP_TYPES: set[str] = {
    "adventure", "leisure", "cultural", "religious",
    "family", "luxury", "budget", "romantic",
}

VALID_TRAVEL_GROUPS: set[str] = {
    "solo", "couple", "family", "friends", "business",
}


class ParseConstraints(BaseModel):
    """Flags indicating which fields were explicitly stated in the query."""

    budget_specified: bool = False
    days_specified: bool = False


class ParseMetadata(BaseModel):
    """Parser provenance and version tracking."""

    parser_version: str = PARSER_VERSION
    source: str = "regex"


class ParsedTripExtraction(BaseModel):
    """Fields extracted by LangChain structured output from a natural language query."""

    destination: str = Field(description="Indian city, state, or tourist region")
    days: int = Field(default=3, ge=1, le=30, description="Trip duration in days")
    budget_inr: Optional[int] = Field(default=None, ge=0, description="Budget in INR if stated")
    preferences: List[str] = Field(
        default_factory=list,
        description="Preferences: beaches, nightlife, food, culture, adventure, shopping, nature, spiritual",
    )
    trip_type: Optional[TripType] = Field(default=None)
    travel_group: Optional[TravelGroup] = Field(default=None)
    constraints: ParseConstraints = Field(default_factory=ParseConstraints)


class ParsedTripRequest(BaseModel):
    """
    Structured output from the query parser.

    Downstream modules (intelligence, RAG, recommendation, optimizer) consume
    this model directly without re-inferring basic trip parameters.
    """

    destination: str
    days: int = Field(ge=1, le=30)
    budget_inr: Optional[int] = Field(default=None, ge=0)
    preferences: List[str] = Field(default_factory=list)
    trip_type: Optional[TripType] = None
    travel_group: Optional[TravelGroup] = None
    raw_query: str = ""
    constraints: ParseConstraints = Field(default_factory=ParseConstraints)
    metadata: ParseMetadata = Field(default_factory=ParseMetadata)
