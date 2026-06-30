"""Geographic utility functions."""

import math


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calculate great-circle distance in kilometres."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def estimate_travel_minutes(distance_km: float, mode: str = "auto") -> int:
    """Estimate travel time from distance."""
    speeds = {"auto": 25, "cab": 30, "metro": 35, "walking": 5}
    speed = speeds.get(mode, 25)
    return max(5, int((distance_km / speed) * 60))
