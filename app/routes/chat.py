"""
Chat routes for the Tourism Guide Chatbot.

Features:
- Intent detection (destination, hotel, restaurant, weather, itinerary, transport)
- Intelligent routing to Supabase data
- LLaMA 3 response formatting
- Conversation history management
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import logging

from app.config import get_settings
from app.session_manager import session_manager
from app.services.chatbot import get_chatbot
from app.services.intent_detector import get_intent_detector
from app.services.supabase_service import get_supabase_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])

settings = get_settings()


class MessageRequest(BaseModel):
    """Request model for chat messages."""
    text: str
    session_id: Optional[str] = None


class MessageResponse(BaseModel):
    """Response model for chat messages."""
    response: str
    status: str
    session_id: str
    message_count: int = 0
    error: Optional[str] = None
    intent: Optional[str] = None
    confidence: Optional[float] = None


class IntentResponse(BaseModel):
    """Response model for intent detection."""
    intent: str
    confidence: float
    entity: Optional[str]
    raw_query: str


def get_or_create_session(session_id: Optional[str] = None) -> str:
    """
    Get an existing session or create a new one.
    
    Args:
        session_id: Existing session ID (optional)
        
    Returns:
        Session ID string
    """
    if session_id and session_manager.get_session(session_id):
        return session_id
    return session_manager.create_session()


@router.post("/message", response_model=MessageResponse)
async def send_message(request: MessageRequest) -> MessageResponse:
    """
    Send a message to the chatbot with intent detection and routing.
    
    This endpoint:
    - Detects user intent (destination, hotel, restaurant, weather, itinerary, transport)
    - Routes to appropriate Supabase data
    - Formats response using Groq LLaMA 3
    - Maintains conversation history
    
    Args:
        request: MessageRequest containing text and optional session_id
        
    Returns:
        MessageResponse with bot's response, intent, and metadata
    """
    user_text = request.text.strip()
    
    if not user_text:
        return MessageResponse(
            response="Please provide a message.",
            status="error",
            session_id="",
            error="Empty message provided"
        )
    
    try:
        # Get or create session
        session_id = get_or_create_session(request.session_id)
        
        # Process message with intent detection
        chatbot = get_chatbot()
        bot_response = await chatbot.process_message(user_text)
        
        # Detect intent for response metadata
        intent_detector = get_intent_detector()
        detected_intent = intent_detector.detect_intent(user_text)
        
        # Save messages to session history
        session_manager.add_message(session_id, "user", user_text)
        session_manager.add_message(session_id, "assistant", bot_response)
        
        # Get message count
        history = session_manager.get_history(session_id) or []
        message_count = len(history)
        
        return MessageResponse(
            response=bot_response,
            status="success",
            session_id=session_id,
            message_count=message_count,
            intent=detected_intent.intent.value,
            confidence=round(detected_intent.confidence, 2)
        )
        
    except Exception as e:
        logger.error(f"Error in send_message: {str(e)}", exc_info=True)
        return MessageResponse(
            response="An error occurred processing your message. Please try again.",
            status="error",
            session_id=request.session_id or "",
            error=str(e)
        )


@router.post("/detect-intent", response_model=IntentResponse)
async def detect_intent(request: MessageRequest) -> IntentResponse:
    """
    Detect the intent of a user message without generating a full response.
    
    Useful for frontend to understand what data the user is asking about.
    
    Args:
        request: MessageRequest containing the user's text
        
    Returns:
        IntentResponse with detected intent, confidence, and entity
    """
    try:
        user_text = request.text.strip()
        
        if not user_text:
            raise HTTPException(
                status_code=400,
                detail="Empty message"
            )
        
        intent_detector = get_intent_detector()
        detected = intent_detector.detect_intent(user_text)
        
        return IntentResponse(
            intent=detected.intent.value,
            confidence=round(detected.confidence, 2),
            entity=detected.entity,
            raw_query=detected.raw_query
        )
    
    except Exception as e:
        logger.error(f"Error detecting intent: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error detecting intent: {str(e)}"
        )


@router.get("/session/{session_id}/history")
async def get_conversation_history(session_id: str) -> Dict[str, Any]:
    """
    Get the conversation history for a session.
    
    Args:
        session_id: The session ID
        
    Returns:
        Dictionary with conversation history and metadata
    """
    history = session_manager.get_history(session_id)
    
    if history is None:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session_id,
        "message_count": len(history),
        "history": history,
        "status": "success"
    }


@router.delete("/session/{session_id}")
async def clear_session(session_id: str) -> Dict[str, Any]:
    """
    Clear a conversation session's history.
    
    Args:
        session_id: The session ID
        
    Returns:
        Dictionary with operation status
    """
    success = session_manager.clear_session(session_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session_id,
        "status": "success",
        "message": "Session history cleared"
    }


@router.post("/session/new")
async def create_new_session() -> Dict[str, str]:
    """
    Create a new conversation session.
    
    Returns:
        Dictionary with new session ID
    """
    session_id = session_manager.create_session()
    return {
        "session_id": session_id,
        "status": "success"
    }


@router.get("/destinations")
async def get_destinations() -> Dict[str, Any]:
    """
    Get list of tourism destinations from Supabase.
    Falls back to sample data if Supabase is unavailable.
    """
    try:
        supabase = get_supabase_service()
        destinations = await supabase.get_all_destinations()
        
        if destinations:
            return {
                "destinations": [
                    {
                        "id": d.id,
                        "name": d.name,
                        "state": d.state,
                        "rating": d.rating,
                        "best_season": d.best_season,
                    }
                    for d in destinations
                ],
                "status": "success",
                "source": "supabase"
            }
    except Exception as e:
        logger.warning(f"Could not fetch from Supabase: {str(e)}")
    
    # Fallback to sample data
    sample_destinations = [
        {
            "id": "1",
            "name": "Taj Mahal",
            "state": "Uttar Pradesh",
            "rating": 4.8,
            "best_season": "October to March",
        },
        {
            "id": "2",
            "name": "Goa Beaches",
            "state": "Goa",
            "rating": 4.4,
            "best_season": "November to February",
        },
        {
            "id": "3",
            "name": "Kerala Backwaters",
            "state": "Kerala",
            "rating": 4.7,
            "best_season": "September to March",
        },
    ]
    
    return {
        "destinations": sample_destinations,
        "status": "success",
        "source": "sample_data"
    }


@router.get("/destination/{destination_id}")
async def get_destination(destination_id: str) -> Dict[str, Any]:
    """
    Get details about a specific destination from Supabase.
    
    Args:
        destination_id: The destination UUID or name
        
    Returns:
        Dictionary with destination details including hotels and attractions
    """
    try:
        supabase = get_supabase_service()
        destination = await supabase.get_destination_with_details(destination_id)
        
        if not destination:
            raise HTTPException(status_code=404, detail="Destination not found")
        
        return {
            "destination": {
                "id": destination.id,
                "name": destination.name,
                "state": destination.state,
                "description": destination.description,
                "rating": destination.rating,
                "best_season": destination.best_season,
                "entry_fee": destination.entry_fee,
                "hotels": [
                    {
                        "name": h.name,
                        "price_range": h.price_range,
                        "rating": h.rating,
                    }
                    for h in (destination.hotels or [])
                ],
                "attractions": [
                    {
                        "name": a.name,
                        "type": a.type,
                        "entry_fee": a.entry_fee,
                    }
                    for a in (destination.attractions or [])
                ],
            },
            "status": "success"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching destination: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching destination: {str(e)}"
        )


@router.get("/health")
async def chat_health() -> Dict[str, Any]:
    """Health check for chat service"""
    groq_configured = bool(settings.groq_api_key)
    supabase_configured = bool(settings.supabase_url and settings.supabase_key)
    session_count = session_manager.get_session_count()
    
    return {
        "status": "healthy",
        "groq_api_configured": groq_configured,
        "groq_model": settings.groq_model,
        "supabase_configured": supabase_configured,
        "active_sessions": session_count,
        "features": {
            "intent_detection": True,
            "tourism_routing": supabase_configured,
            "llama3_formatting": groq_configured,
        }
    }
