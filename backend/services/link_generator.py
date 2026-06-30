"""
Utility for constructing redirect URLs to external services.
"""
from typing import Tuple

GOOGLE_MAPS_BASE = "https://maps.google.com"


def generate_maps_link(lat: float, lng: float, place_name: str = "") -> str:
    # encode simple
    return f"{GOOGLE_MAPS_BASE}/?q={lat},{lng}({place_name})"


def generate_directions_link(origin: Tuple[float, float], dest: Tuple[float, float]) -> str:
    return f"{GOOGLE_MAPS_BASE}/dir/{origin[0]},{origin[1]}/{dest[0]},{dest[1]}"


def generate_hotel_link(hotel_id: str, check_in: str, check_out: str) -> str:
    return f"https://example.com/hotels/{hotel_id}?checkin={check_in}&checkout={check_out}"


def generate_restaurant_link(restaurant_id: str, city: str) -> str:
    return f"{GOOGLE_MAPS_BASE}/search/?api=1&query=restaurant+{restaurant_id}+{city}"


def generate_cab_link(pickup: Tuple[float, float], drop: Tuple[float, float]) -> str:
    # Placeholder for Uber deep link
    return f"https://m.uber.com/ul/?action=setPickup&pickup[latitude]={pickup[0]}&pickup[longitude]={pickup[1]}&dropoff[latitude]={drop[0]}&dropoff[longitude]={drop[1]}"
