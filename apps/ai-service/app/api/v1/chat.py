"""
Chat REST API Endpoints

REST API for chat history, conversation management, and AI interactions.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime

from app.core.auth import get_current_user, TokenData
from app.models.conversation import (
    MessageCreate, MessageResponse, ConversationHistory,
    Conversation, ConversationSummary, ConversationAnalytics
)
from app.services.ai_service import ai_service
from app.database.mongodb import (
    get_conversation_history, get_or_create_active_conversation,
    end_conversation, get_conversation_analytics, get_conversations_list
)

router = APIRouter()

@router.get("/debug/auth")
async def debug_auth(current_user: TokenData = Depends(get_current_user)):
    """
    Debug endpoint to test authentication
    """
    return {
        "message": "Authentication successful",
        "user_id": current_user.user_id,
        "email": current_user.email,
        "role": current_user.role
    }

@router.post("/message", response_model=MessageResponse)
async def send_chat_message(
    message: MessageCreate,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Send a chat message and get AI response
    
    Args:
        message: Message to send
        current_user: Authenticated user
        
    Returns:
        MessageResponse: AI response with recommendations
    """
    try:
        # Process message with AI service
        ai_response = await ai_service.process_user_message(
            user_id=current_user.user_id,
            message=message.content,
            session_context=None,  # No session context for REST API
            conversation_id=None
        )
        
        return ai_response
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process message: {str(e)}"
        )

@router.get("/history", response_model=ConversationHistory)
async def get_chat_history(
    conversation_id: Optional[str] = Query(None, description="Specific conversation ID"),
    limit: int = Query(50, ge=1, le=200, description="Number of messages to retrieve"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get chat history for user
    
    Args:
        conversation_id: Optional specific conversation ID
        limit: Number of messages to retrieve
        offset: Offset for pagination
        current_user: Authenticated user
        
    Returns:
        ConversationHistory: User's chat history
    """
    try:
        messages = await get_conversation_history(
            user_id=current_user.user_id,
            conversation_id=conversation_id,
            limit=limit,
            offset=offset
        )
        
        # Determine if there are more messages
        has_more = len(messages) == limit
        
        return ConversationHistory(
            conversation_id=conversation_id or "all",
            user_id=current_user.user_id,
            messages=messages,
            total_messages=len(messages),
            has_more=has_more,
            page=offset // limit + 1,
            per_page=limit
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve chat history: {str(e)}"
        )

@router.post("/conversation/start")
async def start_conversation(
    current_user: TokenData = Depends(get_current_user)
):
    """
    Start a new conversation
    
    Args:
        current_user: Authenticated user
        
    Returns:
        Dict: New conversation details
    """
    try:
        conversation_id = await get_or_create_active_conversation(
            user_id=current_user.user_id
        )
        
        return {
            "conversation_id": conversation_id,
            "user_id": current_user.user_id,
            "status": "active",
            "created_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to start conversation: {str(e)}"
        )

@router.post("/conversation/{conversation_id}/end")
async def end_conversation_endpoint(
    conversation_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    End a conversation
    
    Args:
        conversation_id: Conversation to end
        current_user: Authenticated user
        
    Returns:
        Dict: Conversation end confirmation
    """
    try:
        success = await end_conversation(conversation_id)
        
        if not success:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found or already ended"
            )
        
        return {
            "conversation_id": conversation_id,
            "status": "ended",
            "ended_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to end conversation: {str(e)}"
        )

@router.get("/conversation/{conversation_id}/summary", response_model=ConversationSummary)
async def get_conversation_summary(
    conversation_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get conversation summary
    
    Args:
        conversation_id: Conversation ID
        current_user: Authenticated user
        
    Returns:
        ConversationSummary: Summary of the conversation
    """
    try:
        summary = await ai_service.generate_conversation_summary(conversation_id)
        
        return summary
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate conversation summary: {str(e)}"
        )

@router.get("/conversation/{conversation_id}/analytics", response_model=ConversationAnalytics)
async def get_conversation_analytics_endpoint(
    conversation_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get conversation analytics
    
    Args:
        conversation_id: Conversation ID
        current_user: Authenticated user
        
    Returns:
        ConversationAnalytics: Detailed analytics for the conversation
    """
    try:
        analytics = await get_conversation_analytics(conversation_id)
        
        if not analytics:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found"
            )
        
        return analytics
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get conversation analytics: {str(e)}"
        )

@router.post("/feedback")
async def submit_chat_feedback(
    conversation_id: str,
    rating: int = Query(..., ge=1, le=5, description="Rating from 1 to 5"),
    feedback: Optional[str] = Query(None, description="Optional feedback text"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Submit feedback for a conversation
    
    Args:
        conversation_id: Conversation ID
        rating: Rating from 1 to 5
        feedback: Optional feedback text
        current_user: Authenticated user
        
    Returns:
        Dict: Feedback submission confirmation
    """
    try:
        from app.config.database import get_mongodb
        
        mongodb = await get_mongodb()
        
        feedback_data = {
            "conversation_id": conversation_id,
            "user_id": current_user.user_id,
            "rating": rating,
            "feedback": feedback,
            "submitted_at": datetime.now(),
            "created_at": datetime.now()
        }
        
        await mongodb.conversation_feedback.insert_one(feedback_data)
        
        return {
            "success": True,
            "message": "Feedback submitted successfully",
            "conversation_id": conversation_id,
            "rating": rating
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to submit feedback: {str(e)}"
        )

@router.get("/stats")
async def get_user_chat_stats(
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get user's chat statistics
    
    Args:
        current_user: Authenticated user
        
    Returns:
        Dict: User's chat statistics
    """
    try:
        from app.database.mongodb import get_user_stats
        
        stats = await get_user_stats(current_user.user_id)
        
        if not stats:
            return {
                "user_id": current_user.user_id,
                "total_conversations": 0,
                "total_messages": 0,
                "avg_session_duration": 0,
                "ai_recommendations_received": 0,
                "ai_recommendation_conversion_rate": 0
            }
        
        return stats.dict()
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get user stats: {str(e)}"
        )

@router.get("/conversations")
async def get_conversations_list_endpoint(
    limit: int = Query(20, ge=1, le=100, description="Number of conversations to retrieve"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get list of conversations for user
    
    Args:
        limit: Number of conversations to retrieve
        offset: Offset for pagination
        current_user: Authenticated user
        
    Returns:
        Dict: List of conversations with pagination info
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        logger.info(f"Getting conversations for user {current_user.user_id}, limit={limit}, offset={offset}")
        
        conversations = await get_conversations_list(
            user_id=current_user.user_id,
            limit=limit,
            offset=offset
        )
        
        logger.info(f"Retrieved {len(conversations)} conversations for user {current_user.user_id}")
        
        return {
            "conversations": conversations,
            "total": len(conversations),
            "page": offset // limit + 1,
            "per_page": limit,
            "has_more": len(conversations) == limit,
            "user_id": current_user.user_id
        }
        
    except Exception as e:
        logger.error(f"Failed to get conversations for user {current_user.user_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get conversations list: {str(e)}"
        )

@router.get("/conversations/{conversation_id}")
async def get_conversation_details(
    conversation_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get details of a specific conversation
    
    Args:
        conversation_id: Conversation ID
        current_user: Authenticated user
        
    Returns:
        Dict: Conversation details with messages
    """
    try:
        # Get conversation history for this specific conversation
        messages = await get_conversation_history(
            user_id=current_user.user_id,
            conversation_id=conversation_id,
            limit=1000,  # Get all messages
            offset=0
        )
        
        if not messages:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found"
            )
        
        # Get conversation metadata
        from app.database.mongodb import get_mongodb
        db = await get_mongodb()
        conversation = await db.conversations.find_one({"_id": conversation_id})
        
        if not conversation:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found"
            )
        
        return {
            "conversation_id": conversation_id,
            "title": conversation.get("title", "Untitled Conversation"),
            "created_at": conversation.get("created_at"),
            "updated_at": conversation.get("updated_at"),
            "status": conversation.get("status", "active"),
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp,
                    "message_type": msg.message_type
                } for msg in messages
            ],
            "message_count": len(messages),
            "user_id": current_user.user_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get conversation details: {str(e)}"
        )

@router.post("/conversations/{conversation_id}/continue")
async def continue_conversation(
    conversation_id: str,
    message: MessageCreate,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Continue an existing conversation with a new message
    
    Args:
        conversation_id: Conversation ID to continue
        message: New message to add
        current_user: Authenticated user
        
    Returns:
        MessageResponse: AI response
    """
    try:
        # Verify conversation exists and belongs to user
        from app.database.mongodb import get_mongodb
        db = await get_mongodb()
        conversation = await db.conversations.find_one({
            "_id": conversation_id,
            "user_id": current_user.user_id
        })
        
        if not conversation:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found"
            )
        
        # Process message with AI service, passing the conversation_id
        ai_response = await ai_service.process_user_message(
            user_id=current_user.user_id,
            message=message.content,
            session_context=None,
            conversation_id=conversation_id
        )
        
        # Update conversation status to active
        await db.conversations.update_one(
            {"_id": conversation_id},
            {
                "$set": {
                    "status": "active",
                    "updated_at": datetime.now()
                }
            }
        )
        
        return ai_response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to continue conversation: {str(e)}"
        )