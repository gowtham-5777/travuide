"""
Configuration settings for Travuide backend.
Uses Pydantic settings for environment variable management.
"""

from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = Field(default="sqlite+aiosqlite:///./travuide.db")  # default to sqlite for development

    # Security
    jwt_secret: str = Field(default="your-secret-key-change-in-production")
    jwt_algorithm: str = Field(default="HS256")
    jwt_expiration_hours: int = Field(default=24)

    # CORS
    cors_origins: str = Field(default="http://localhost:3000,http://127.0.0.1:3000")
    cors_origins_list: List[str] = Field(default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"])

    # External APIs
    google_maps_api_key: str = Field(default="")
    amadeus_client_id: str = Field(default="")
    amadeus_client_secret: str = Field(default="")

    # AI Models
    ollama_base_url: str = Field(default="http://localhost:11434")
    ollama_model: str = Field(default="llama3.2:3b")
    embedding_model: str = Field(default="all-MiniLM-L6-v2")

    # Redis
    redis_url: str = Field(default="redis://localhost:6379")

    # App settings
    debug: bool = Field(default=True)
    log_level: str = Field(default="INFO")

    class Config:
        env_file = ".env"
        case_sensitive = False

# Global settings instance
settings = Settings()