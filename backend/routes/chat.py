"""
Chat routes for AI-powered travel planning conversations.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from schemas import ChatMessage, ChatResponse

router = APIRouter()

@router.post("/", response_model=ChatResponse)
async def chat(message: ChatMessage, db: AsyncSession = Depends(get_db)):
    """Process user chat message and return AI response with itinerary."""
    # temporary echo response for frontend integration
    return ChatResponse(
        response=f"You said: {message.message}",
        itinerary=None,
        conversation_id=message.conversation_id or "conv1",
        suggestions=["Where would you like to go next?"],
    )