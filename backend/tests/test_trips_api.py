"""Trip planning API tests."""

import pytest


@pytest.mark.asyncio
async def test_plan_trip_end_to_end(client):
    response = await client.post(
        "/api/v1/plan-trip",
        json={"query": "Plan a 3-day Goa trip under 15000 with beaches and nightlife"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["destination"] == "Goa"
    assert data["days"] == 3
    assert data["parsed_query"]["destination"] == "Goa"
    assert "day1" in data["itinerary"]["day_plans"]
    assert data["itinerary"]["cost"]["total"] > 0


@pytest.mark.asyncio
async def test_plan_trip_kerala(client):
    response = await client.post(
        "/api/v1/plan-trip",
        json={"query": "Plan a 5-day Kerala backwaters trip with nature and food"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["destination"] == "Kerala"
    assert data["days"] == 5
    assert len(data["itinerary"]["day_plans"]) >= 1
    assert data["itinerary"]["cost"]["total"] > 0


@pytest.mark.asyncio
async def test_plan_trip_kashmir(client):
    response = await client.post(
        "/api/v1/plan-trip",
        json={"query": "Plan a 4-day Kashmir honeymoon with adventure"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["destination"] == "Kashmir"
    assert data["days"] == 4
    assert "day1" in data["itinerary"]["day_plans"]
    assert data["itinerary"]["cost"]["total"] > 0


@pytest.mark.asyncio
async def test_plan_trip_manali(client):
    response = await client.post(
        "/api/v1/plan-trip",
        json={"query": "Plan a 3-day Manali adventure trip"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["destination"] == "Manali"
    assert data["itinerary"]["cost"]["total"] > 0


@pytest.mark.asyncio
async def test_plan_trip_validates_query(client):
    response = await client.post("/api/v1/plan-trip", json={"query": "ab"})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_trip_not_found(client):
    response = await client.get("/api/v1/trip/99999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_trips_anonymous(client):
    response = await client.get("/api/v1/trips")
    assert response.status_code == 200
    data = response.json()
    assert data["trips"] == []
    assert data["total"] == 0
