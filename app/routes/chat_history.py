"""API routes for chat history management"""
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
import logging

from app.services.supabase_service import get_supabase_service, SupabaseService
from app.models.supabase_models import ChatMessage, ChatHistoryResponse

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/chat-history",
    tags=["Chat History"],
    responses={
        404: {"description": "Resource not found"},
        500: {"description": "Internal server error"},
    },
)


class SaveChatRequest(BaseModel):
    """Request model for saving a chat message"""
    user_id: str
    message: str
    response: str
    destination_id: str = None


class ChatHistoryRequest(BaseModel):
    """Request model for retrieving chat history"""
    user_id: str


@router.post("/save", response_model=ChatMessage)
async def save_chat_message(
    request: SaveChatRequest,
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Save a chat message to the database
    
    Args:
        request: SaveChatRequest containing user_id, message, response, and optional destination_id
    
    Returns:
        Saved ChatMessage with ID and timestamp
    """
    try:
        if not request.user_id or len(request.user_id.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="user_id is required"
            )
        
        if not request.message or len(request.message.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="message is required"
            )
        
        if not request.response or len(request.response.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="response is required"
            )
        
        chat_message = await supabase.save_chat_message(
            user_id=request.user_id.strip(),
            message=request.message.strip(),
            response=request.response.strip(),
            destination_id=request.destination_id
        )
        
        if not chat_message:
            raise HTTPException(
                status_code=500,
                detail="Failed to save chat message. Ensure chat_history table exists in Supabase."
            )
        
        return chat_message
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving chat message: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save chat message: {str(e)}"
        )


@router.get("/{user_id}", response_model=ChatHistoryResponse)
async def get_chat_history(
    user_id: str,
    limit: int = Query(50, ge=1, le=500, description="Number of messages to retrieve"),
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Get chat history for a specific user
    
    Args:
        user_id: ID of the user
        limit: Maximum number of messages to retrieve (default: 50, max: 500)
    
    Returns:
        ChatHistoryResponse with list of messages
    """
    try:
        if not user_id or len(user_id.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="user_id is required"
            )
        
        history = await supabase.get_chat_history(user_id.strip(), limit)
        return history
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching chat history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch chat history: {str(e)}"
        )


@router.get("/{user_id}/destination/{destination_id}", response_model=ChatHistoryResponse)
async def get_chat_history_for_destination(
    user_id: str,
    destination_id: str,
    limit: int = Query(20, ge=1, le=200, description="Number of messages to retrieve"),
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Get chat history for a user regarding a specific destination
    
    Args:
        user_id: ID of the user
        destination_id: ID of the destination
        limit: Maximum number of messages to retrieve (default: 20, max: 200)
    
    Returns:
        ChatHistoryResponse with filtered messages
    """
    try:
        if not user_id or len(user_id.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="user_id is required"
            )
        
        if not destination_id or len(destination_id.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="destination_id is required"
            )
        
        history = await supabase.get_chat_history_for_destination(
            user_id.strip(),
            destination_id.strip(),
            limit
        )
        return history
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching chat history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch chat history: {str(e)}"
        )


@router.delete("/{user_id}")
async def delete_chat_history(
    user_id: str,
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Delete all chat history for a user
    
    Args:
        user_id: ID of the user
    
    Returns:
        Success message
    """
    try:
        if not user_id or len(user_id.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="user_id is required"
            )
        
        success = await supabase.delete_chat_history(user_id.strip())
        
        if not success:
            raise HTTPException(
                status_code=500,
                detail="Failed to delete chat history"
            )
        
        return {
            "status": "success",
            "message": f"Chat history deleted for user {user_id}",
            "user_id": user_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting chat history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete chat history: {str(e)}"
        )
