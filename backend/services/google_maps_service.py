"""
Mockable Google Maps API service.
Provides wrappers for places, directions, and geocoding.
"""
from typing import List, Dict, Any

# In real implementation you'd import httpx or aiohttp and perform requests

async def get_places_nearby(lat: float, lng: float, place_type: str) -> List[Dict[str, Any]]:
    """Return a list of nearby places of the given type around coordinates.
    Currently returns mock data. Replace with real Google Places API call.
    """
    # sample mock
    return [
        {
            "name": f"Sample {place_type.title()}",
            "rating": 4.5,
            "location": {"lat": lat + 0.001, "lng": lng + 0.001},
            "place_id": "mock_place_1",
            "types": [place_type],
        }
    ]

async def get_directions(origin: Dict[str, float], destination: Dict[str, float], mode: str = "driving") -> Dict[str, Any]:
    """Return mock directions between two coordinates."
    """
    return {
        "distance": "5 km",
        "duration": "15 mins",
        "steps": [
            {"instruction": "Head north", "distance": "1 km", "duration": "3 mins"},
            {"instruction": "Turn right", "distance": "4 km", "duration": "12 mins"},
        ],
    }

async def geocode_address(address: str) -> Dict[str, float]:
    """Return mock latitude/longitude for an address."
    """
    return {"lat": 11.2588, "lng": 75.7804}  # Kochi coordinates
