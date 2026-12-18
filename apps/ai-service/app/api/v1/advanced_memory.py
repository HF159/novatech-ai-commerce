"""
Advanced Memory Management API Endpoints

Provides REST API endpoints for:
- Continuous conversation management
- Memory optimization
- Memory status and statistics
- Voice call integration
- Context retrieval
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, Field

from app.core.auth import get_current_user
from app.services.advanced_memory_service import AdvancedBusinessMemoryManager
from app.services.continuous_conversation_service import ContinuousConversationManager
from app.models.advanced_memory import OptimizationResult

logger = logging.getLogger(__name__)

# Initialize services
memory_manager = AdvancedBusinessMemoryManager()
conversation_manager = ContinuousConversationManager()

# Create router
router = APIRouter()


# ========================================
# Request/Response Models
# ========================================

class MessageRequest(BaseModel):
    """Request model for sending messages"""
    content: str = Field(..., min_length=1, max_length=10000)
    message_type: str = Field(default="text", pattern="^(text|voice_call)$")


class MessageResponse(BaseModel):
    """Response model for message processing"""
    response: str
    processing_time: Optional[float] = None
    tokens_used: Optional[int] = None
    intent: Optional[str] = None
    data_accessed: List[str] = Field(default_factory=list)
    endpoints_used: List[str] = Field(default_factory=list)


class VoiceCallRequest(BaseModel):
    """Request model for voice call processing"""
    call_transcript: List[Dict[str, Any]] = Field(..., min_items=1)


class MemoryStatsResponse(BaseModel):
    """Response model for memory statistics"""
    exists: bool
    short_memory_messages: Optional[int] = None
    long_memory_summaries: Optional[int] = None
    last_activity: Optional[datetime] = None
    last_optimization: Optional[datetime] = None
    optimization_count: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ConversationSummaryResponse(BaseModel):
    """Response model for conversation summary"""
    user_id: str
    recent_messages: List[Dict[str, Any]] = Field(default_factory=list)
    recent_summaries: List[Dict[str, Any]] = Field(default_factory=list)
    message_count: int = 0
    last_activity: Optional[datetime] = None
    business_priorities: List[str] = Field(default_factory=list)
    communication_style: str = ""


# ========================================
# Message Processing Endpoints
# ========================================

@router.post("/message", response_model=MessageResponse)
async def send_message(
    request: MessageRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Send a message in continuous conversation
    
    - Processes message with full memory context
    - Updates memory automatically
    - Triggers summarization if needed
    - Returns AI response with metadata
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # Process message
        result = await conversation_manager.handle_message(
            user_id=str(user_id),
            message_content=request.content,
            message_type=request.message_type
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to process message: {result['error']}"
            )
        
        return MessageResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to send message: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/voice-call")
async def process_voice_call(
    request: VoiceCallRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Process a complete voice call transcript
    
    - Processes entire call as conversation
    - Triggers summarization after call
    - Returns processing results
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # Process voice call
        result = await conversation_manager.handle_voice_call(
            user_id=str(user_id),
            call_transcript=request.call_transcript
        )
        
        if not result.get("call_processed", False):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to process voice call: {result.get('error', 'Unknown error')}"
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to process voice call: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


# ========================================
# Memory Management Endpoints
# ========================================

@router.get("/memory/stats", response_model=MemoryStatsResponse)
async def get_memory_stats(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get memory statistics for the current user
    
    - Returns memory usage statistics
    - Shows last activity and optimization info
    - Useful for monitoring memory health
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        stats = await memory_manager.get_memory_stats(str(user_id))
        
        return MemoryStatsResponse(**stats)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get memory stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/memory/optimize")
async def optimize_memory(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Manually optimize memory for token reduction
    
    - Compresses all memory variables
    - Maintains functionality while reducing size
    - Returns optimization results and statistics
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        result = await conversation_manager.optimize_memory(str(user_id))
        
        if not result.get("optimization_result", {}).get("status") == "optimization_complete":
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Optimization failed: {result.get('error', 'Unknown error')}"
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to optimize memory: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/memory/summarize")
async def force_memory_summarization(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Force memory summarization (for testing or manual triggers)
    
    - Manually triggers memory summarization
    - Updates all memory variables
    - Returns summarization results
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        result = await conversation_manager.force_memory_summarization(str(user_id))
        
        if not result.get("summarization_completed", False):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Summarization failed: {result.get('error', 'Unknown error')}"
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to force memory summarization: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/memory/status")
async def check_memory_status(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Check memory status and summarization needs
    
    - Returns current memory status
    - Shows if summarization is needed
    - Provides threshold information
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        result = await conversation_manager.check_memory_status(str(user_id))
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to check memory status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


# ========================================
# Conversation Management Endpoints
# ========================================

@router.get("/conversation/summary", response_model=ConversationSummaryResponse)
async def get_conversation_summary(
    limit: int = 10,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get recent conversation summary
    
    - Returns recent messages and summaries
    - Shows business priorities and communication style
    - Useful for understanding conversation context
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        result = await conversation_manager.get_conversation_summary(
            str(user_id), 
            limit=min(limit, 50)
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get conversation summary: {result['error']}"
            )
        
        return ConversationSummaryResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get conversation summary: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/context")
async def get_ai_context(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get complete AI context for the user
    
    - Returns all memory variables
    - Shows complete context used by AI
    - Useful for debugging and understanding AI responses
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        context = await memory_manager.get_context_for_ai(str(user_id))
        
        return context.to_context_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get AI context: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


# ========================================
# Health and Testing Endpoints
# ========================================

@router.get("/health")
async def memory_system_health():
    """
    Check health of the advanced memory system
    
    - Tests MongoDB connection
    - Tests AI service connection
    - Returns system status
    """
    try:
        # Test MongoDB connection
        mongodb_healthy = True
        try:
            db = await memory_manager.get_db()
            await db.command("ping")
        except Exception as e:
            mongodb_healthy = False
            logger.error(f"MongoDB health check failed: {str(e)}")
        
        # Test AI service connection
        ai_healthy = True
        try:
            response = await memory_manager.ai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": "test"}],
                max_tokens=1
            )
        except Exception as e:
            ai_healthy = False
            logger.error(f"AI service health check failed: {str(e)}")
        
        return {
            "status": "healthy" if mongodb_healthy and ai_healthy else "unhealthy",
            "components": {
                "mongodb": "healthy" if mongodb_healthy else "unhealthy",
                "ai_service": "healthy" if ai_healthy else "unhealthy"
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }


# ========================================
# Laravel API Integration Endpoints
# ========================================

@router.post("/feedback")
async def handle_feedback(
    feedback_data: Dict[str, Any],
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Handle owner feedback for confusion tracking and learning
    
    - Detects confusion patterns from owner feedback
    - Learns from corrections to improve future responses
    - Tracks successful interactions for positive reinforcement
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # Validate required fields
        required_fields = ["original_query", "ai_response", "owner_feedback", "endpoint_used"]
        for field in required_fields:
            if field not in feedback_data:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Missing required field: {field}"
                )
        
        result = await conversation_manager.handle_owner_feedback(
            user_id=str(user_id),
            original_query=feedback_data["original_query"],
            ai_response=feedback_data["ai_response"],
            owner_feedback=feedback_data["owner_feedback"],
            endpoint_used=feedback_data["endpoint_used"]
        )
        
        return {
            "success": True,
            "feedback_result": result,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to handle feedback: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/confusion/prevention")
async def get_confusion_prevention(
    query: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get confusion prevention suggestions for a query
    
    - Returns prevention rules based on learned patterns
    - Suggests best endpoints for the query
    - Provides confusion statistics
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        suggestions = await conversation_manager.get_confusion_prevention_suggestions(
            user_id=str(user_id),
            query=query
        )
        
        return {
            "success": True,
            "suggestions": suggestions,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get confusion prevention suggestions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/laravel/endpoints")
async def get_laravel_endpoints(
    query: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get available Laravel API endpoints with personalized suggestions
    
    - Returns all available Laravel API functions
    - Provides personalized relevance scores
    - Suggests best endpoints for specific queries
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # Get available functions from Laravel function calling
        from app.services.laravel_function_calling import LaravelFunctionCalling
        laravel_functions = LaravelFunctionCalling()
        
        available_functions = await laravel_functions.get_available_functions(str(user_id))
        
        if query:
            # Get endpoint suggestions for specific query
            suggestions = await laravel_functions.laravel_service.get_endpoint_suggestions(query, str(user_id))
            return {
                "success": True,
                "available_functions": available_functions,
                "query_suggestions": suggestions,
                "query": query,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "success": True,
                "available_functions": available_functions,
                "timestamp": datetime.now().isoformat()
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get Laravel endpoints: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/laravel/query")
async def process_laravel_query(
    query_data: Dict[str, Any],
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Process business query with Laravel API integration
    
    - Uses OpenAI function calling for Laravel API access
    - Provides intelligent endpoint selection
    - Returns comprehensive business insights
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        query = query_data.get("query")
        if not query:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Query is required"
            )
        
        # Process the query using Laravel function calling
        from app.services.laravel_function_calling import LaravelFunctionCalling
        laravel_functions = LaravelFunctionCalling()
        
        result = await laravel_functions.process_business_query_with_functions(
            user_id=str(user_id),
            query=query
        )
        
        return {
            "success": True,
            "query_result": result,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to process Laravel query: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )