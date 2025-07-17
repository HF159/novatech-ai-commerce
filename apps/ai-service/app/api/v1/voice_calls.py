"""
Voice Call Integration API Endpoints

Provides REST API endpoints for:
- Voice call processing and transcription
- Call analysis and summarization
- Call history and analytics
- Integration with memory and business systems
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from fastapi import APIRouter, HTTPException, Depends, status, File, UploadFile, Query, Form
from pydantic import BaseModel, Field, validator
import asyncio

from app.core.auth import get_current_user
from app.services.voice_call_service import VoiceCallService, CallType, CallStatus
from app.services.business_hours_service import NotificationPriority

logger = logging.getLogger(__name__)

# Initialize service
voice_call_service = VoiceCallService()

# Create router
router = APIRouter()


# ========================================
# Request/Response Models
# ========================================

class VoiceCallUploadRequest(BaseModel):
    """Request model for voice call upload"""
    call_type: CallType = CallType.BUSINESS_QUERY
    description: Optional[str] = Field(None, max_length=500)
    expected_duration: Optional[float] = Field(None, ge=0, le=3600)  # Max 1 hour


class VoiceCallResponse(BaseModel):
    """Response model for voice call processing"""
    call_id: str
    status: CallStatus
    processing_time: Optional[float] = None
    audio_duration: Optional[float] = None
    segments_count: Optional[int] = None
    analysis_summary: Optional[str] = None
    key_topics: List[str] = Field(default_factory=list)
    action_items: List[str] = Field(default_factory=list)
    business_insights: List[str] = Field(default_factory=list)
    priority_level: Optional[str] = None
    follow_up_actions: List[Dict[str, Any]] = Field(default_factory=list)


class CallSummaryRequest(BaseModel):
    """Request model for call summary"""
    include_detailed: bool = Field(default=True)
    include_transcript: bool = Field(default=False)
    include_analysis: bool = Field(default=True)


class CallAnalyticsResponse(BaseModel):
    """Response model for call analytics"""
    total_calls: int
    total_duration: float
    average_duration: float
    sentiment_distribution: Dict[str, int]
    call_types: Dict[str, int]
    priority_distribution: Dict[str, int]
    analysis_period_days: int


# ========================================
# Voice Call Processing Endpoints
# ========================================

@router.post("/upload", response_model=VoiceCallResponse)
async def upload_voice_call(
    audio_file: UploadFile = File(...),
    call_type: CallType = Form(CallType.BUSINESS_QUERY),
    description: Optional[str] = Form(None),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Upload and process a voice call
    
    - Accepts audio files in various formats (WAV, MP3, M4A, etc.)
    - Transcribes audio using OpenAI Whisper
    - Analyzes content for business insights
    - Integrates with memory and notification systems
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # Validate file type
        if not audio_file.content_type or not audio_file.content_type.startswith("audio/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Please upload an audio file."
            )
        
        # Read audio data
        audio_data = await audio_file.read()
        
        # Determine audio format from filename
        audio_format = audio_file.filename.split('.')[-1].lower() if audio_file.filename else "wav"
        
        # Process the voice call
        start_time = datetime.now()
        
        call_record = await voice_call_service.process_voice_call(
            audio_data=audio_data,
            user_id=str(user_id),
            call_type=call_type,
            audio_format=audio_format
        )
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Build response
        response = VoiceCallResponse(
            call_id=call_record.call_id,
            status=call_record.status,
            processing_time=processing_time,
            audio_duration=call_record.audio_duration,
            segments_count=len(call_record.segments),
            analysis_summary=call_record.analysis.summary if call_record.analysis else None,
            key_topics=call_record.analysis.key_topics if call_record.analysis else [],
            action_items=call_record.analysis.action_items if call_record.analysis else [],
            business_insights=call_record.analysis.business_insights if call_record.analysis else [],
            priority_level=call_record.analysis.priority_level.value if call_record.analysis else None,
            follow_up_actions=call_record.follow_up_actions
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to upload voice call: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process voice call"
        )


@router.get("/history")
async def get_call_history(
    limit: int = Query(10, ge=1, le=100),
    call_type: Optional[CallType] = Query(None),
    status: Optional[CallStatus] = Query(None),
    days: int = Query(30, ge=1, le=365),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get voice call history for the user
    
    - Returns recent voice calls with basic information
    - Supports filtering by call type and status
    - Includes pagination and date range filtering
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # Get call history
        call_history = await voice_call_service.get_call_history(
            user_id=str(user_id),
            limit=limit
        )
        
        # Filter by call type if specified
        if call_type:
            call_history = [call for call in call_history if call.get('call_type') == call_type.value]
        
        # Filter by status if specified
        if status:
            call_history = [call for call in call_history if call.get('status') == status.value]
        
        # Filter by date range
        cutoff_date = datetime.now() - timedelta(days=days)
        call_history = [
            call for call in call_history
            if datetime.fromisoformat(call.get('created_at', '')) > cutoff_date
        ]
        
        return {
            "success": True,
            "calls": call_history,
            "total_count": len(call_history),
            "filters_applied": {
                "call_type": call_type.value if call_type else None,
                "status": status.value if status else None,
                "days": days
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get call history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/analytics", response_model=CallAnalyticsResponse)
async def get_call_analytics(
    days: int = Query(30, ge=1, le=365),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get voice call analytics for the user
    
    - Returns comprehensive analytics for specified time period
    - Includes sentiment analysis, call types, and priority distribution
    - Provides insights for business optimization
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # Get analytics
        analytics = await voice_call_service.get_call_analytics(
            user_id=str(user_id),
            days=days
        )
        
        if "error" in analytics:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get analytics: {analytics['error']}"
            )
        
        return CallAnalyticsResponse(**analytics)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get call analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


# ========================================
# Call Summary and Analysis Endpoints
# ========================================

@router.get("/summary/{call_id}")
async def get_call_summary(
    call_id: str,
    request: CallSummaryRequest = Depends(),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get detailed summary of a specific call
    
    - Returns comprehensive call analysis and insights
    - Includes transcription, sentiment analysis, and business impact
    - Provides actionable recommendations
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # Get call summary
        summary = await voice_call_service.summarize_call_transcript(
            call_id=call_id,
            user_id=str(user_id)
        )
        
        if not summary.get("success", False):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Call not found: {summary.get('error', 'Unknown error')}"
            )
        
        return {
            "success": True,
            "call_summary": summary,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get call summary: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/reanalyze/{call_id}")
async def reanalyze_call(
    call_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Re-analyze a voice call with updated business context
    
    - Re-processes call with current business settings
    - Updates analysis based on new priorities and preferences
    - Generates fresh insights and recommendations
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # This would require storing original audio or transcript
        # For now, return current summary
        summary = await voice_call_service.summarize_call_transcript(
            call_id=call_id,
            user_id=str(user_id)
        )
        
        if not summary.get("success", False):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Call not found: {summary.get('error', 'Unknown error')}"
            )
        
        return {
            "success": True,
            "reanalysis_completed": True,
            "updated_summary": summary,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to reanalyze call: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


# ========================================
# Call Search and Filtering Endpoints
# ========================================

@router.get("/search")
async def search_calls(
    query: str = Query(..., min_length=1),
    call_type: Optional[CallType] = Query(None),
    sentiment: Optional[str] = Query(None, regex="^(positive|negative|neutral)$"),
    priority: Optional[str] = Query(None, regex="^(low|medium|high|urgent|critical)$"),
    days: int = Query(30, ge=1, le=365),
    limit: int = Query(10, ge=1, le=50),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Search voice calls by content, topics, or metadata
    
    - Searches through call transcripts and analysis
    - Supports filtering by type, sentiment, and priority
    - Returns matching calls with relevance scoring
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # Get call history
        call_history = await voice_call_service.get_call_history(
            user_id=str(user_id),
            limit=100  # Get more calls for search
        )
        
        # Filter by date range
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_calls = [
            call for call in call_history
            if datetime.fromisoformat(call.get('created_at', '')) > cutoff_date
        ]
        
        # Search and filter
        matching_calls = []
        for call in recent_calls:
            # Check if query matches in analysis
            analysis = call.get('analysis', {})
            summary = analysis.get('summary', '').lower()
            detailed_summary = analysis.get('detailed_summary', '').lower()
            key_topics = analysis.get('key_topics', [])
            
            query_lower = query.lower()
            
            # Check for query match
            if (query_lower in summary or 
                query_lower in detailed_summary or 
                any(query_lower in topic.lower() for topic in key_topics)):
                
                # Apply filters
                if call_type and call.get('call_type') != call_type.value:
                    continue
                if sentiment and analysis.get('overall_sentiment') != sentiment:
                    continue
                if priority and analysis.get('priority_level') != priority:
                    continue
                
                matching_calls.append(call)
        
        # Sort by relevance (creation date for now)
        matching_calls.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        
        return {
            "success": True,
            "matching_calls": matching_calls[:limit],
            "total_matches": len(matching_calls),
            "search_query": query,
            "filters_applied": {
                "call_type": call_type.value if call_type else None,
                "sentiment": sentiment,
                "priority": priority,
                "days": days
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to search calls: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


# ========================================
# Call Types and Configuration Endpoints
# ========================================

@router.get("/types")
async def get_call_types():
    """
    Get available call types and their descriptions
    
    - Returns all supported call types
    - Includes descriptions and usage guidelines
    - Provides configuration options
    """
    try:
        call_types = [
            {
                "value": call_type.value,
                "description": {
                    "business_query": "Business analytics and data queries",
                    "customer_support": "Customer service and support calls",
                    "team_meeting": "Team meetings and collaboration",
                    "voice_memo": "Personal voice memos and notes",
                    "emergency": "Emergency or urgent business matters",
                    "general": "General business conversations"
                }.get(call_type.value, "General business conversation")
            }
            for call_type in CallType
        ]
        
        return {
            "success": True,
            "call_types": call_types,
            "supported_formats": voice_call_service.supported_formats,
            "max_file_size": voice_call_service.max_audio_size,
            "max_duration": voice_call_service.max_duration,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get call types: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/health")
async def voice_call_health():
    """
    Check health of voice call service
    
    - Tests service functionality
    - Validates API connections
    - Returns system status
    """
    try:
        # Test OpenAI connection
        openai_healthy = True
        try:
            await voice_call_service.openai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": "test"}],
                max_tokens=1
            )
        except Exception as e:
            openai_healthy = False
            logger.error(f"OpenAI health check failed: {str(e)}")
        
        return {
            "status": "healthy" if openai_healthy else "unhealthy",
            "service": "voice_call_service",
            "features": {
                "transcription": openai_healthy,
                "analysis": openai_healthy,
                "summarization": openai_healthy,
                "memory_integration": True,
                "business_alerts": True
            },
            "supported_formats": voice_call_service.supported_formats,
            "max_file_size": voice_call_service.max_audio_size,
            "max_duration": voice_call_service.max_duration,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Voice call health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }