"""Query parser tests — regex fallback path (no OpenAI/LangChain dependency)."""

import pytest

from app.config.settings import settings
from app.services.query_parser import QueryParser


@pytest.fixture(autouse=True)
def disable_openai(monkeypatch):
    """Force regex fallback in all parser tests."""
    monkeypatch.setattr(settings, "openai_api_key", "")


@pytest.fixture
def parser() -> QueryParser:
    return QueryParser()


@pytest.mark.asyncio
async def test_goa_under_15000(parser: QueryParser):
    query = "Plan a 4 day Goa trip under 15000 with beaches, nightlife and local food"
    result = await parser.parse(query)

    assert result.destination == "Goa"
    assert result.days == 4
    assert result.budget_inr == 15000
    assert "beaches" in result.preferences
    assert "nightlife" in result.preferences
    assert "food" in result.preferences
    assert result.constraints.budget_specified is True
    assert result.constraints.days_specified is True
    assert result.raw_query == query
    assert result.metadata.parser_version == "1.0"
    assert isinstance(result.model_dump(), dict)


@pytest.mark.asyncio
async def test_solo_hyderabad_trip(parser: QueryParser):
    query = "Solo Hyderabad trip"
    result = await parser.parse(query)

    assert result.destination == "Hyderabad"
    assert result.travel_group == "solo"
    assert result.constraints.days_specified is False
    assert result.days == 3


@pytest.mark.asyncio
async def test_family_jaipur_vacation(parser: QueryParser):
    query = "Family Jaipur vacation"
    result = await parser.parse(query)

    assert result.destination == "Jaipur"
    assert result.travel_group == "family"
    assert result.trip_type == "family"


@pytest.mark.asyncio
async def test_religious_varanasi_trip(parser: QueryParser):
    query = "Religious Varanasi trip"
    result = await parser.parse(query)

    assert result.destination == "Varanasi"
    assert result.trip_type == "religious"


@pytest.mark.asyncio
async def test_missing_budget(parser: QueryParser):
    query = "3 day Goa trip with beaches"
    result = await parser.parse(query)

    assert result.destination == "Goa"
    assert result.days == 3
    assert result.budget_inr is None
    assert result.constraints.budget_specified is False
    assert result.constraints.days_specified is True
    assert "beaches" in result.preferences


@pytest.mark.asyncio
async def test_missing_days(parser: QueryParser):
    query = "Goa trip under 10000"
    result = await parser.parse(query)

    assert result.destination == "Goa"
    assert result.budget_inr == 10000
    assert result.constraints.days_specified is False
    assert result.days == 3
    assert result.constraints.budget_specified is True


@pytest.mark.asyncio
async def test_romantic_getaway_trip_type(parser: QueryParser):
    query = "romantic Goa getaway"
    result = await parser.parse(query)

    assert result.destination == "Goa"
    assert result.trip_type == "romantic"


@pytest.mark.asyncio
async def test_parser_returns_pydantic_model(parser: QueryParser):
    result = await parser.parse("2 day Delhi trip")
    assert result.model_dump()["destination"] == "Delhi"
    assert result.model_dump()["metadata"]["parser_version"] == "1.0"


@pytest.mark.asyncio
async def test_langchain_parser_path(monkeypatch, parser: QueryParser):
    """When OpenAI is configured, LangChain structured output path is preferred."""
    monkeypatch.setattr(settings, "openai_api_key", "test-key")

    async def mock_parse_langchain(query: str):
        return parser._build_from_dict(
            {
                "destination": "Kerala",
                "days": 5,
                "budget_inr": None,
                "preferences": ["nature", "food"],
                "trip_type": "leisure",
                "travel_group": "couple",
                "constraints": {"days_specified": True, "budget_specified": False},
            },
            query,
            source="langchain",
        )

    monkeypatch.setattr(parser, "_parse_langchain", mock_parse_langchain)

    result = await parser.parse("5 day Kerala trip with nature and food")
    assert result.destination == "Kerala"
    assert result.days == 5
    assert result.metadata.source == "langchain"
    assert "nature" in result.preferences
