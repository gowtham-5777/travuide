"""
Mockable Amadeus travel data service.
Provides hotel and flight search wrappers.
"""
from typing import List, Dict, Any

# For now return static examples

async def search_hotels(city: str, check_in: str, check_out: str, max_price: float = None) -> List[Dict[str, Any]]:
    return [
        {
            "id": "hotel123",
            "name": f"{city.title()} Grand Hotel",
            "price_per_night": 120.0,
            "rating": 4.3,
            "booking_url": "https://example.com/hotel123",
        }
    ]

async def search_flights(origin: str, destination: str, date: str) -> List[Dict[str, Any]]:
    return [
        {
            "id": "flight456",
            "airline": "Sample Air",
            "departure_time": f"{date}T08:00:00",
            "arrival_time": f"{date}T10:00:00",
            "duration": "2h",
            "price": 200.0,
        }
    ]
