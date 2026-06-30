"""
RAG Engine — retrieve relevant places from the knowledge base.

Uses LangChain (DirectoryLoader, TextLoader, RecursiveCharacterTextSplitter,
OpenAI/HuggingFace embeddings, FAISS vector store) when available; falls back
to keyword/tag matching for reliability without heavy ML deps at runtime.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from langchain_core.documents import Document

from app.config.settings import settings
from app.core.pipeline import PlaceCandidate
from app.schemas.parsed_trip import ParsedTripRequest
from app.services.knowledge_base import (
    DATA_DIR,
    get_matching_cities,
    get_places_for_city,
    load_attractions,
    load_food,
    parse_guide_attractions,
    resolve_destination,
)

_vector_store = None
_place_registry: Dict[str, dict] = {}


def _get_embeddings():
    """Prefer OpenAI embeddings when configured; otherwise HuggingFace."""
    if settings.openai_api_key:
        from langchain_openai import OpenAIEmbeddings

        return OpenAIEmbeddings(
            api_key=settings.openai_api_key,
            model="text-embedding-3-small",
        )

    from langchain_community.embeddings import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(model_name=settings.embedding_model)


def _place_to_document(place: dict) -> Document:
    """Convert a curated place record into a LangChain Document."""
    content = (
        f"{place['name']} in {place['city']}, {place.get('state', '')}: "
        f"{place.get('category', 'attraction')}. "
        f"Tags: {', '.join(place.get('tags', []))}."
    )
    return Document(
        page_content=content,
        metadata={
            "doc_type": "place",
            "place_id": place["id"],
            "city": place.get("city", ""),
            "state": place.get("state", ""),
        },
    )


def _load_guide_documents() -> List[Document]:
    """Load and chunk markdown travel guides from the knowledge base directory."""
    kb_dir = DATA_DIR / "knowledge_base"
    if not kb_dir.exists():
        return []

    from langchain_community.document_loaders import DirectoryLoader, TextLoader
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    loader = DirectoryLoader(
        str(kb_dir),
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
        show_progress=False,
        use_multithreading=False,
    )
    raw_docs = loader.load()
    if not raw_docs:
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n## ", "\n### ", "\n", " "],
    )
    chunks = splitter.split_documents(raw_docs)
    for doc in chunks:
        source = Path(doc.metadata.get("source", "")).stem.lower()
        doc.metadata["doc_type"] = "guide"
        doc.metadata["region"] = source
    return chunks


def _build_documents() -> List[Document]:
    """Build LangChain documents from JSON places and markdown guides."""
    places = load_attractions() + load_food()
    documents = [_place_to_document(place) for place in places]
    documents.extend(_load_guide_documents())
    return documents


def _try_load_vector_store() -> bool:
    """Build or reuse the LangChain FAISS vector store."""
    global _vector_store, _place_registry
    if _vector_store is not None:
        return True

    try:
        from langchain_community.vectorstores import FAISS

        places = load_attractions() + load_food()
        if not places:
            return False

        _place_registry = {place["id"]: place for place in places}
        documents = _build_documents()
        if not documents:
            return False

        _vector_store = FAISS.from_documents(documents, _get_embeddings())
        return True
    except Exception:
        return False


def _dict_to_candidate(place: dict, score: float = 0.0) -> PlaceCandidate:
    return PlaceCandidate(
        id=place["id"],
        name=place["name"],
        city=place["city"],
        category=place.get("category", "attraction"),
        lat=place["lat"],
        lng=place["lng"],
        rating=place.get("rating", 4.0),
        popularity=place.get("popularity", 0.5),
        avg_cost_inr=place.get("avg_cost_inr", 500),
        duration_hours=place.get("duration_hours", 2.0),
        tags=place.get("tags", []),
        recommendation_score=score,
    )


def _place_in_destination(place: dict, destination: str) -> bool:
    matching = get_matching_cities(destination)
    city = place.get("city", "").lower()
    state = place.get("state", "").lower()
    dest_lower = destination.lower()
    resolved = resolve_destination(destination).lower()
    if city in matching:
        return True
    if state and (state == dest_lower or state == resolved):
        return True
    return False


def _guide_region_matches(region: str, destination: str) -> bool:
    """Check if a guide chunk region matches the parsed destination."""
    region_lower = region.lower()
    dest_lower = destination.lower()
    resolved = resolve_destination(destination).lower()
    if region_lower in {dest_lower, resolved}:
        return True
    matching = get_matching_cities(destination)
    return region_lower in matching


def _keyword_retrieve(parsed: ParsedTripRequest, k: int = 20) -> List[PlaceCandidate]:
    """Fallback retrieval using tag and preference matching."""
    places = get_places_for_city(parsed.destination)
    if not places:
        places = parse_guide_attractions(parsed.destination)
    scored: List[tuple[float, dict]] = []

    for place in places:
        score = place.get("popularity", 0.5)
        tags = set(place.get("tags", []))
        for pref in parsed.preferences:
            if pref in tags:
                score += 0.3
        if parsed.trip_type and parsed.trip_type in tags:
            score += 0.2
        scored.append((score, place))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [_dict_to_candidate(p, s) for s, p in scored[:k]]


def _retrieve_from_vector_store(parsed: ParsedTripRequest, k: int = 20) -> List[PlaceCandidate]:
    """LangChain FAISS similarity search with destination-aware filtering."""
    query_text = (
        f"{parsed.destination} trip: {', '.join(parsed.preferences)} "
        f"{parsed.trip_type or ''}"
    )
    results = _vector_store.similarity_search_with_score(query_text, k=k * 4)

    candidates: List[PlaceCandidate] = []
    seen_ids: set[str] = set()
    guide_regions: set[str] = set()

    for doc, score in results:
        doc_type = doc.metadata.get("doc_type")
        if doc_type == "place":
            place_id = doc.metadata.get("place_id")
            if not place_id or place_id in seen_ids:
                continue
            place = _place_registry.get(place_id)
            if not place or not _place_in_destination(place, parsed.destination):
                continue
            seen_ids.add(place_id)
            candidates.append(_dict_to_candidate(place, float(1.0 - score)))
        elif doc_type == "guide":
            region = doc.metadata.get("region", "")
            if region and _guide_region_matches(region, parsed.destination):
                guide_regions.add(region)

        if len(candidates) >= k:
            break

    if len(candidates) < k and guide_regions:
        for place in get_places_for_city(parsed.destination):
            if place["id"] in seen_ids:
                continue
            if _place_in_destination(place, parsed.destination):
                candidates.append(_dict_to_candidate(place, place.get("popularity", 0.5)))
                seen_ids.add(place["id"])
            if len(candidates) >= k:
                break

    return candidates[:k]


def retrieve(parsed: ParsedTripRequest, k: int = 20) -> List[PlaceCandidate]:
    """Retrieve top-K candidate places for the parsed trip."""
    if _try_load_vector_store():
        candidates = _retrieve_from_vector_store(parsed, k)
        if candidates:
            return candidates

    return _keyword_retrieve(parsed, k)
