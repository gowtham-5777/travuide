"""Knowledge base loader for destinations, attractions, and food."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Set

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

# Region → cities included when user queries a state/region name
REGION_CITIES: Dict[str, List[str]] = {
    "kerala": ["Kochi", "Munnar", "Alleppey", "Wayanad", "Kovalam", "Thekkady"],
    "kashmir": ["Srinagar", "Gulmarg", "Pahalgam", "Sonamarg"],
    "jammu and kashmir": ["Srinagar", "Gulmarg", "Pahalgam", "Sonamarg"],
    "rajasthan": ["Jaipur", "Udaipur", "Jodhpur"],
    "himachal pradesh": ["Manali", "Shimla", "Dharamshala"],
    "uttarakhand": ["Rishikesh", "Haridwar", "Nainital"],
    "tamil nadu": ["Chennai", "Madurai", "Ooty"],
    "west bengal": ["Kolkata", "Darjeeling"],
    "uttar pradesh": ["Agra", "Varanasi", "Lucknow"],
}

# Alias → canonical destination name used for display and lookup
DESTINATION_ALIASES: Dict[str, str] = {
    "bangalore": "Bangalore",
    "bengaluru": "Bangalore",
    "new delhi": "Delhi",
    "bom": "Mumbai",
    "bombay": "Mumbai",
    "cochin": "Kochi",
    "kochi": "Kochi",
    "alleppey": "Alleppey",
    "alappuzha": "Alleppey",
    "munnar": "Munnar",
    "wayanad": "Wayanad",
    "thekkady": "Thekkady",
    "kovalam": "Kovalam",
    "srinagar": "Srinagar",
    "gulmarg": "Gulmarg",
    "pahalgam": "Pahalgam",
    "sonamarg": "Sonamarg",
    "kashmir": "Kashmir",
    "kerala": "Kerala",
    "jammu and kashmir": "Kashmir",
    "j&k": "Kashmir",
    "god's own country": "Kerala",
    "varanasi": "Varanasi",
    "banaras": "Varanasi",
    "benares": "Varanasi",
    "calcutta": "Kolkata",
    "madras": "Chennai",
    "shimla": "Shimla",
    "simla": "Shimla",
    "manali": "Manali",
    "rishikesh": "Rishikesh",
    "udaipur": "Udaipur",
    "agra": "Agra",
    "taj mahal": "Agra",
}

SUPPORTED_DESTINATIONS: List[str] = [
    "Goa",
    "Hyderabad",
    "Bangalore",
    "Delhi",
    "Jaipur",
    "Kerala",
    "Kashmir",
    "Mumbai",
    "Chennai",
    "Kolkata",
    "Agra",
    "Udaipur",
    "Manali",
    "Shimla",
    "Rishikesh",
    "Varanasi",
    "Kochi",
    "Munnar",
    "Alleppey",
    "Srinagar",
]


@lru_cache(maxsize=1)
def load_destinations() -> List[Dict[str, Any]]:
    with open(DATA_DIR / "destinations.json", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_attractions() -> List[Dict[str, Any]]:
    with open(DATA_DIR / "attractions.json", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_food() -> List[Dict[str, Any]]:
    with open(DATA_DIR / "food.json", encoding="utf-8") as f:
        return json.load(f)


def resolve_destination(name: str) -> str:
    """Normalize a destination name via aliases."""
    key = name.strip().lower()
    if key in REGION_CITIES:
        return name.strip().title() if name.strip().islower() else name.strip()
    return DESTINATION_ALIASES.get(key, name.strip())


def get_region_cities(destination: str) -> List[str]:
    """Return cities belonging to a region, or [destination] for a single city."""
    key = destination.lower()
    if key in REGION_CITIES:
        return REGION_CITIES[key]
    resolved = DESTINATION_ALIASES.get(key, destination)
    resolved_key = resolved.lower()
    if resolved_key in REGION_CITIES:
        return REGION_CITIES[resolved_key]
    return [resolved]


def get_matching_cities(destination: str) -> Set[str]:
    """All city names that should match for a given destination query."""
    resolved = resolve_destination(destination)
    cities: Set[str] = set()

    for city in get_region_cities(resolved):
        cities.add(city.lower())

    cities.add(resolved.lower())
    cities.add(destination.lower())

    dest_lower = destination.lower()
    for region, region_cities in REGION_CITIES.items():
        if dest_lower == region or resolved.lower() == region:
            cities.update(c.lower() for c in region_cities)

    for item in load_attractions() + load_food():
        city = item.get("city", "")
        state = item.get("state", "")
        if city.lower() == dest_lower or state.lower() == dest_lower:
            cities.add(city.lower())
        if resolved.lower() == state.lower():
            cities.add(city.lower())

    return cities


def get_destination(city: str) -> Dict[str, Any] | None:
    city_lower = city.lower()
    resolved = resolve_destination(city).lower()
    for dest in load_destinations():
        if (
            dest["name"].lower() == city_lower
            or dest["id"] == city_lower
            or dest["name"].lower() == resolved
            or dest.get("state", "").lower() == city_lower
            or dest.get("state", "").lower() == resolved
        ):
            return dest
    return None


def _place_matches_destination(place: Dict[str, Any], matching_cities: Set[str], destination: str) -> bool:
    city = place.get("city", "").lower()
    state = place.get("state", "").lower()
    dest_lower = destination.lower()
    resolved = resolve_destination(destination).lower()

    if city in matching_cities:
        return True
    if state and (state == dest_lower or state == resolved):
        return True
    if city == dest_lower or city == resolved:
        return True
    return False


def get_places_for_city(city: str) -> List[Dict[str, Any]]:
    """Return all attractions and food spots for a city, region, or state."""
    matching = get_matching_cities(city)
    places: List[Dict[str, Any]] = []
    seen: Set[str] = set()
    for item in load_attractions() + load_food():
        pid = item.get("id", item.get("name", ""))
        if pid in seen:
            continue
        if _place_matches_destination(item, matching, city):
            places.append(item)
            seen.add(pid)
    return places


def load_markdown_guides() -> Dict[str, str]:
    """Load markdown travel guides from knowledge_base directory."""
    guides: Dict[str, str] = {}
    kb_dir = DATA_DIR / "knowledge_base"
    if not kb_dir.exists():
        return guides
    for path in kb_dir.glob("*.md"):
        guides[path.stem.lower()] = path.read_text(encoding="utf-8")
    return guides


def get_guide_for_destination(destination: str) -> str | None:
    """Return markdown guide text for a destination if available."""
    guides = load_markdown_guides()
    key = destination.lower()
    if key in guides:
        return guides[key]
    resolved = resolve_destination(destination).lower()
    if resolved in guides:
        return guides[resolved]
    for region, cities in REGION_CITIES.items():
        if key == region or resolved == region:
            if region.split()[0] in guides:
                return guides[region.split()[0]]
    return None


def parse_guide_attractions(destination: str) -> List[Dict[str, Any]]:
    """Extract attraction stubs from markdown guides as fallback data."""
    guide = get_guide_for_destination(destination)
    if not guide:
        return []

    places: List[Dict[str, Any]] = []
    dest = resolve_destination(destination)
    matching_cities = get_region_cities(dest)
    default_city = matching_cities[0] if matching_cities else dest

    for line in guide.splitlines():
        match = re.match(r"^-\s+([^:]+):\s*(.+)$", line.strip())
        if not match:
            continue
        name = match.group(1).strip()
        desc = match.group(2).strip()
        if len(name) < 3:
            continue
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
        places.append({
            "id": f"guide_{slug}",
            "name": name,
            "city": default_city,
            "state": dest if dest in ("Kerala", "Kashmir") else "",
            "category": "attraction",
            "tags": ["culture"],
            "avg_cost_inr": 300,
            "rating": 4.2,
            "popularity": 0.6,
            "lat": 0.0,
            "lng": 0.0,
            "duration_hours": 2.0,
            "description": desc,
        })
    return places[:12]
