"""Pytest configuration and fixtures."""

import os

import pytest
from httpx import ASGITransport, AsyncClient

# Use isolated test database before app imports settings
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./test_travuide.db")

from app.database import init_db  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
async def setup_database():
    """Create tables before running tests."""
    await init_db()


@pytest.fixture
async def client():
    """Async HTTP client for API tests."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
