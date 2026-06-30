"""
Thin entry-point wrapper for backward compatibility.

Run with: uvicorn main:app --reload
"""

from app.main import app

__all__ = ["app"]
