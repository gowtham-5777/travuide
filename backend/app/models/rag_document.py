"""RAG document model for knowledge base storage."""

from sqlalchemy import Column, DateTime, Integer, JSON, String, Text, func

from app.models.base import Base


class RAGDocument(Base):
    """Chunked knowledge base document with optional embedding."""

    __tablename__ = "rag_documents"

    id = Column(Integer, primary_key=True, index=True)
    city = Column(String, nullable=False, index=True)
    content = Column(Text, nullable=False)
    embedding_vector = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
