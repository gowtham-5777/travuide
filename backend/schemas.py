"""
Pydantic schemas for request/response validation.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    preferences: Optional[Dict[str, Any]] = Field(default_factory=dict)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)

class UserResponse(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: Optional[UserResponse] = None
    email_verified: Optional[bool] = None
    verification_token: Optional[str] = None

# Itinerary schemas
class ItineraryBase(BaseModel):
    destination: str
    start_date: datetime
    end_date: datetime
    budget: Optional[str] = None
    interests: Optional[List[str]] = Field(default_factory=list)

class ItineraryCreate(ItineraryBase):
    pass

class ItineraryResponse(ItineraryBase):
    id: int
    user_id: int
    json_content: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True

# Chat schemas
class ChatMessage(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    itinerary: Optional[Dict[str, Any]] = None
    conversation_id: str
    suggestions: Optional[List[str]] = None

# Redirect schemas
class RedirectRequest(BaseModel):
    url_type: str  # e.g., "maps", "directions", "hotel", "restaurant", "cab"
    params: Dict[str, Any]  # Dynamic parameters for the redirect

class RedirectResponse(BaseModel):
    redirect_url: str
    provider: str
    tracking_id: Optional[str] = None

# Health schemas
class HealthResponse(BaseModel):
    status: str
    service: Optional[str] = None
    database: Optional[str] = None
    services: Optional[Dict[str, bool]] = None