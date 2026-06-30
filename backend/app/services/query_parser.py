"""
Two-stage query parser: LangChain structured extraction with regex fallback.

Stage 1 — ChatOpenAI + Pydantic structured output (when API key is available).
Stage 2 — Deterministic regex/keyword parser (fallback or enrichment).
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.config.settings import settings
from app.schemas.parsed_trip import (
    PARSER_VERSION,
    VALID_TRAVEL_GROUPS,
    VALID_TRIP_TYPES,
    ParseConstraints,
    ParsedTripExtraction,
    ParseMetadata,
    ParsedTripRequest,
)
from app.services.knowledge_base import DESTINATION_ALIASES, resolve_destination

DEFAULT_DAYS = 3

KNOWN_DESTINATIONS: List[str] = [
    "New Delhi",
    "Bengaluru",
    "Hyderabad",
    "Bangalore",
    "Varanasi",
    "Jaipur",
    "Chennai",
    "Kolkata",
    "Mumbai",
    "Goa",
    "Delhi",
    "Kerala",
    "Kochi",
    "Kashmir",
    "Srinagar",
    "Gulmarg",
    "Pahalgam",
    "Munnar",
    "Alleppey",
    "Agra",
    "Udaipur",
    "Rishikesh",
    "Manali",
    "Shimla",
    "Jammu and Kashmir",
]

PREFERENCE_PATTERNS: List[Tuple[str, List[str]]] = [
    ("beaches", [r"\bbeaches?\b", r"\bcoast(?:al)?\b"]),
    ("nightlife", [r"\bnight\s*life\b", r"\bnightlife\b", r"\bclubs?\b", r"\bparty\b"]),
    ("food", [r"\blocal\s+food\b", r"\bstreet\s+food\b", r"\bfood\b", r"\bcuisine\b", r"\bculinary\b"]),
    ("culture", [r"\bculture\b", r"\bcultural\b", r"\bheritage\b", r"\bmuseums?\b"]),
    ("adventure", [r"\badventure\b", r"\btrekking?\b", r"\bhiking\b"]),
    ("shopping", [r"\bshopping\b", r"\bmarkets?\b"]),
    ("nature", [r"\bnature\b", r"\bwildlife\b", r"\bscenic\b"]),
    ("spiritual", [r"\btemples?\b", r"\bspiritual\b"]),
]

TRIP_TYPE_PATTERNS: List[Tuple[str, List[str]]] = [
    ("romantic", [r"\bromantic\b", r"\bhoneymoon\b", r"\bgetaway\b"]),
    ("family", [r"\bfamily\b"]),
    ("religious", [r"\breligious\b", r"\bpilgrimage\b", r"\bspiritual\b", r"\btemple\b"]),
    ("adventure", [r"\badventure\b", r"\btrekking?\b"]),
    ("luxury", [r"\bluxury\b", r"\bpremium\b", r"\blavish\b"]),
    ("budget", [r"\bbudget\b", r"\bcheap\b", r"\beconomical\b"]),
    ("cultural", [r"\bcultural\b", r"\bheritage\b", r"\bhistory\b"]),
    ("leisure", [r"\bleisure\b", r"\brelaxed?\b", r"\bvacation\b", r"\bholiday\b"]),
]

TRAVEL_GROUP_PATTERNS: List[Tuple[str, List[str]]] = [
    ("solo", [r"\bsolo\b", r"\balone\b"]),
    ("couple", [r"\bcouple\b", r"\btwo\s+of\s+us\b"]),
    ("family", [r"\bfamily\b", r"\bkids?\b", r"\bchildren\b"]),
    ("friends", [r"\bfriends?\b", r"\bgroup\s+trip\b", r"\bgang\b"]),
    ("business", [r"\bbusiness\b", r"\bwork\s+trip\b", r"\bcorporate\b"]),
]

LANGCHAIN_SYSTEM_PROMPT = """You are a travel query parser for India trips.
Extract structured trip parameters from the user query.
- destination: required Indian city, state, or region
- days: integer 1-30; default 3 if not stated; set constraints.days_specified accordingly
- budget_inr: integer in INR if stated, else null; set constraints.budget_specified accordingly
- preferences: choose from beaches, nightlife, food, culture, adventure, shopping, nature, spiritual
- trip_type: adventure, leisure, cultural, religious, family, luxury, budget, romantic, or null
- travel_group: solo, couple, family, friends, business, or null

Normalize "local food" and "street food" to preference "food"."""


class QueryParser:
    """Parse natural language trip queries into ParsedTripRequest."""

    async def parse(self, query: str) -> ParsedTripRequest:
        """Parse query using LangChain first, regex fallback on failure."""
        query = query.strip()
        if not query:
            raise ValueError("Query cannot be empty")

        if settings.openai_api_key:
            try:
                result = await self._parse_langchain(query)
                if result.destination:
                    return result
            except Exception:
                pass

        return self._parse_regex(query)

    async def _parse_langchain(self, query: str) -> ParsedTripRequest:
        """Stage 1: LangChain ChatOpenAI structured extraction."""
        llm = ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
            temperature=0,
        )
        structured_llm = llm.with_structured_output(ParsedTripExtraction)
        prompt = ChatPromptTemplate.from_messages([
            ("system", LANGCHAIN_SYSTEM_PROMPT),
            ("human", "{query}"),
        ])
        chain = prompt | structured_llm
        extraction: ParsedTripExtraction = await chain.ainvoke({"query": query})

        data: Dict[str, Any] = {
            "destination": extraction.destination,
            "days": extraction.days,
            "budget_inr": extraction.budget_inr,
            "preferences": extraction.preferences,
            "trip_type": extraction.trip_type,
            "travel_group": extraction.travel_group,
            "constraints": extraction.constraints.model_dump(),
        }
        return self._build_from_dict(data, query, source="langchain")

    def _parse_regex(self, query: str) -> ParsedTripRequest:
        """Stage 2: Deterministic regex and keyword extraction."""
        data: Dict[str, Any] = {
            "destination": self._extract_destination(query),
            "days": self._extract_days(query),
            "budget_inr": self._extract_budget(query),
            "preferences": self._extract_preferences(query),
            "trip_type": self._extract_trip_type(query),
            "travel_group": self._extract_travel_group(query),
            "constraints": {
                "budget_specified": self._extract_budget(query) is not None,
                "days_specified": self._extract_days_specified(query),
            },
        }
        return self._build_from_dict(data, query, source="regex")

    def _build_from_dict(
        self,
        data: Dict[str, Any],
        raw_query: str,
        source: str,
    ) -> ParsedTripRequest:
        """Normalize raw dict into validated ParsedTripRequest."""
        constraints_raw = data.get("constraints") or {}
        days_specified = bool(constraints_raw.get("days_specified", False))
        budget_specified = bool(constraints_raw.get("budget_specified", False))

        days = data.get("days")
        if days is None or not days_specified:
            extracted_days = self._extract_days(raw_query) if not days_specified else days
            if not days_specified:
                days_specified = self._extract_days_specified(raw_query)
            days = extracted_days if extracted_days else DEFAULT_DAYS
        days = max(1, min(30, int(days)))

        budget = data.get("budget_inr")
        if budget is None and not budget_specified:
            budget = self._extract_budget(raw_query)
            budget_specified = budget is not None
        if budget is not None:
            budget = int(budget)

        destination = data.get("destination") or self._extract_destination(raw_query)
        if not destination:
            raise ValueError("Could not extract destination from query")
        destination = resolve_destination(destination)

        preferences = self._normalize_preferences(
            data.get("preferences") or self._extract_preferences(raw_query)
        )

        trip_type = data.get("trip_type") or self._extract_trip_type(raw_query)
        if trip_type and trip_type not in VALID_TRIP_TYPES:
            trip_type = None

        travel_group = data.get("travel_group") or self._extract_travel_group(raw_query)
        if travel_group and travel_group not in VALID_TRAVEL_GROUPS:
            travel_group = None

        return ParsedTripRequest(
            destination=destination,
            days=days,
            budget_inr=budget,
            preferences=preferences,
            trip_type=trip_type,
            travel_group=travel_group,
            raw_query=raw_query,
            constraints=ParseConstraints(
                budget_specified=budget_specified,
                days_specified=days_specified,
            ),
            metadata=ParseMetadata(parser_version=PARSER_VERSION, source=source),
        )

    def _extract_destination(self, query: str) -> Optional[str]:
        lower = query.lower()
        for dest in sorted(KNOWN_DESTINATIONS, key=len, reverse=True):
            if dest.lower() in lower:
                return resolve_destination(DESTINATION_ALIASES.get(dest.lower(), dest))
        for alias, canonical in sorted(DESTINATION_ALIASES.items(), key=lambda x: len(x[0]), reverse=True):
            if alias in lower:
                return resolve_destination(canonical)
        match = re.search(
            r"(?:to|in|for|visit)\s+([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?)",
            query,
        )
        if match:
            candidate = match.group(1).strip()
            return resolve_destination(DESTINATION_ALIASES.get(candidate.lower(), candidate))
        return None

    def _extract_days_specified(self, query: str) -> bool:
        return bool(
            re.search(r"\b\d+\s*[-]?\s*days?\b", query, re.IGNORECASE)
            or re.search(r"\b\d+\s*d\b", query, re.IGNORECASE)
        )

    def _extract_days(self, query: str) -> int:
        patterns = [
            r"\b(\d+)\s*[-]?\s*days?\b",
            r"\b(\d+)\s*d\b",
        ]
        for pattern in patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                return max(1, min(30, int(match.group(1))))
        return DEFAULT_DAYS

    def _extract_budget(self, query: str) -> Optional[int]:
        patterns = [
            r"under\s*₹?\s*([\d,]+)",
            r"under\s+([\d,]+)",
            r"budget\s*(?:of)?\s*₹?\s*([\d,]+)",
            r"₹\s*([\d,]+)",
            r"\bINR\s*([\d,]+)",
            r"\bRs\.?\s*([\d,]+)",
        ]
        for pattern in patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                return int(match.group(1).replace(",", ""))
        return None

    def _extract_preferences(self, query: str) -> List[str]:
        found: List[str] = []
        for pref, patterns in PREFERENCE_PATTERNS:
            for pattern in patterns:
                if re.search(pattern, query, re.IGNORECASE):
                    found.append(pref)
                    break
        return self._normalize_preferences(found)

    def _normalize_preferences(self, preferences: List[str]) -> List[str]:
        normalized: List[str] = []
        mapping = {
            "beach": "beaches",
            "local food": "food",
            "street food": "food",
            "cuisine": "food",
            "night life": "nightlife",
        }
        for pref in preferences:
            key = pref.lower().strip()
            canonical = mapping.get(key, key)
            if canonical not in normalized:
                normalized.append(canonical)
        return normalized

    def _match_keyword(self, query: str, patterns: List[Tuple[str, List[str]]]) -> Optional[str]:
        for label, regexes in patterns:
            for pattern in regexes:
                if re.search(pattern, query, re.IGNORECASE):
                    return label
        return None

    def _extract_trip_type(self, query: str) -> Optional[str]:
        return self._match_keyword(query, TRIP_TYPE_PATTERNS)

    def _extract_travel_group(self, query: str) -> Optional[str]:
        return self._match_keyword(query, TRAVEL_GROUP_PATTERNS)


# Module-level singleton for dependency injection
_parser = QueryParser()


async def parse_query(query: str) -> ParsedTripRequest:
    """Parse a natural language trip query."""
    return await _parser.parse(query)
