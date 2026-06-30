"""
SQLAlchemy models for Travuide database.
"""

from sqlalchemy import Boolean, Column, Integer, String, DateTime, Text, JSON, ForeignKey, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

class User(Base):
    """User model for authentication and preferences."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    email_verified = Column(Boolean, default=False)
    preferences = Column(JSON, default=dict)  # e.g., {"budget": "medium", "pace": "relaxed", "interests": ["food", "culture"]}
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    itineraries = relationship("Itinerary", back_populates="user")
    search_logs = relationship("SearchLog", back_populates="user")

class Itinerary(Base):
    """Itinerary model for saved travel plans."""
    __tablename__ = "itineraries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    destination = Column(String, nullable=False)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    budget = Column(String)  # e.g., "low", "medium", "high"
    interests = Column(JSON, default=list)  # e.g., ["food", "culture", "adventure"]
    json_content = Column(JSON, nullable=False)  # Full itinerary JSON
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="itineraries")

class SearchLog(Base):
    """Log model for user search queries."""
    __tablename__ = "search_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    query = Column(Text, nullable=False)
    destination = Column(String)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="search_logs")

class RAGDocument(Base):
    """Document model for RAG knowledge base."""
    __tablename__ = "rag_documents"

    id = Column(Integer, primary_key=True, index=True)
    city = Column(String, nullable=False, index=True)
    content = Column(Text, nullable=False)  # Chunked text content
    embedding_vector = Column(JSON)  # Store FAISS-compatible vector or use pgvector extension
    created_at = Column(DateTime(timezone=True), server_default=func.now())