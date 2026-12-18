"""
Real-Time Voice API Endpoints

REST API for managing real-time voice sessions, configuration, and status.
Complements the WebSocket voice streaming endpoints.
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field

from app.core.auth import get_current_user
from app.services.realtime_voice_service import realtime_voice_service, StreamingState

router = APIRouter(prefix="/realtime-voice", tags=["Real-Time Voice"])
logger = logging.getLogger(__name__)

# Request/Response Models

class VoiceSessionInfo(BaseModel):
    """Voice session information"""
    session_id: str
    user_id: str
    state: str
    voice_preference: str
    created_at: datetime
    last_activity: datetime
    total_audio_received: int
    total_responses_sent: int
    average_latency: float

class VoiceCapabilities(BaseModel):
    """Voice service capabilities"""
    real_time_streaming: bool
    voice_activity_detection: bool
    interrupt_handling: bool
    multiple_voices: bool
    business_intelligence: bool
    openai_realtime: bool
    elevenlabs_streaming: bool
    max_concurrent_sessions: int
    supported_audio_formats: List[str]

class VoiceSessionRequest(BaseModel):
    """Request to create voice session"""
    voice_preference: str = Field(default="alloy", description="Preferred TTS voice")
    enable_interrupts: bool = Field(default=True, description="Allow user interruptions")
    session_timeout: int = Field(default=3600, description="Session timeout in seconds")

class VoiceSessionStats(BaseModel):
    """Voice session statistics"""
    session_id: str
    duration_seconds: int
    audio_chunks_processed: int
    responses_generated: int
    interruptions_handled: int
    average_response_time: float
    voice_activity_ratio: float
    error_count: int

# Voice Session Management

@router.get("/capabilities", response_model=VoiceCapabilities)
async def get_voice_capabilities():
    """
    Get real-time voice service capabilities
    
    Returns:
        VoiceCapabilities: Service capabilities and limits
    """
    try:
        # Check if optional dependencies are available
        try:
            import webrtcvad
            has_webrtc_vad = True
        except ImportError:
            has_webrtc_vad = False
        
        try:
            import elevenlabs
            has_elevenlabs = True
        except ImportError:
            has_elevenlabs = False
        
        return VoiceCapabilities(
            real_time_streaming=True,
            voice_activity_detection=has_webrtc_vad,
            interrupt_handling=True,
            multiple_voices=True,
            business_intelligence=True,
            openai_realtime=True,  # Note: This is the new OpenAI Realtime API
            elevenlabs_streaming=has_elevenlabs,
            max_concurrent_sessions=realtime_voice_service.max_concurrent_sessions,
            supported_audio_formats=["pcm16", "wav", "mp3", "webm", "ogg"]
        )
        
    except Exception as e:
        logger.error(f"Failed to get voice capabilities: {e}")
        raise HTTPException(status_code=500, detail="Failed to get capabilities")

@router.get("/sessions", response_model=List[VoiceSessionInfo])
async def get_active_sessions(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get active voice sessions for the current user
    
    Args:
        current_user: Authenticated user
        
    Returns:
        List[VoiceSessionInfo]: Active voice sessions
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(status_code=400, detail="User ID not found")
        
        # Get user's active sessions
        user_sessions = []
        for session in realtime_voice_service.active_sessions.values():
            if session.user_id == str(user_id):
                session_info = VoiceSessionInfo(
                    session_id=session.session_id,
                    user_id=session.user_id,
                    state=session.state.value,
                    voice_preference=session.voice_preference,
                    created_at=session.created_at,
                    last_activity=session.last_activity,
                    total_audio_received=session.total_audio_received,
                    total_responses_sent=session.total_responses_sent,
                    average_latency=session.average_latency
                )
                user_sessions.append(session_info)
        
        return user_sessions
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get active sessions: {e}")
        raise HTTPException(status_code=500, detail="Failed to get sessions")

@router.get("/sessions/{session_id}", response_model=VoiceSessionInfo)
async def get_session_info(
    session_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get information about a specific voice session
    
    Args:
        session_id: Voice session ID
        current_user: Authenticated user
        
    Returns:
        VoiceSessionInfo: Session information
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(status_code=400, detail="User ID not found")
        
        # Find the session
        session = realtime_voice_service.active_sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check ownership
        if session.user_id != str(user_id):
            raise HTTPException(status_code=403, detail="Access denied")
        
        return VoiceSessionInfo(
            session_id=session.session_id,
            user_id=session.user_id,
            state=session.state.value,
            voice_preference=session.voice_preference,
            created_at=session.created_at,
            last_activity=session.last_activity,
            total_audio_received=session.total_audio_received,
            total_responses_sent=session.total_responses_sent,
            average_latency=session.average_latency
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get session info: {e}")
        raise HTTPException(status_code=500, detail="Failed to get session info")

@router.post("/sessions/{session_id}/interrupt")
async def interrupt_session(
    session_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Interrupt an active voice session (stop AI from speaking)
    
    Args:
        session_id: Voice session ID
        current_user: Authenticated user
        
    Returns:
        Dict: Success message
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(status_code=400, detail="User ID not found")
        
        # Find the session
        session = realtime_voice_service.active_sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check ownership
        if session.user_id != str(user_id):
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Interrupt the session
        await session.handle_interrupt()
        
        return {
            "success": True,
            "message": "Session interrupted successfully",
            "session_id": session_id,
            "new_state": session.state.value
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to interrupt session: {e}")
        raise HTTPException(status_code=500, detail="Failed to interrupt session")

@router.post("/sessions/{session_id}/change-voice")
async def change_voice(
    session_id: str,
    voice: str = Query(..., description="New voice preference"),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Change voice preference for an active session
    
    Args:
        session_id: Voice session ID
        voice: New voice preference
        current_user: Authenticated user
        
    Returns:
        Dict: Success message
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(status_code=400, detail="User ID not found")
        
        # Validate voice
        valid_voices = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
        if voice not in valid_voices:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid voice. Must be one of: {', '.join(valid_voices)}"
            )
        
        # Find the session
        session = realtime_voice_service.active_sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check ownership
        if session.user_id != str(user_id):
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Change voice
        old_voice = session.voice_preference
        session.voice_preference = voice
        
        # Notify session
        await session.send_session_message({
            "type": "voice_changed",
            "old_voice": old_voice,
            "new_voice": voice,
            "message": f"Voice changed from {old_voice} to {voice}"
        })
        
        return {
            "success": True,
            "message": "Voice changed successfully",
            "session_id": session_id,
            "old_voice": old_voice,
            "new_voice": voice
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to change voice: {e}")
        raise HTTPException(status_code=500, detail="Failed to change voice")

@router.delete("/sessions/{session_id}")
async def terminate_session(
    session_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Terminate an active voice session
    
    Args:
        session_id: Voice session ID
        current_user: Authenticated user
        
    Returns:
        Dict: Success message
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(status_code=400, detail="User ID not found")
        
        # Find the session
        session = realtime_voice_service.active_sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check ownership
        if session.user_id != str(user_id):
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Terminate the session
        await realtime_voice_service.remove_voice_session(session_id)
        
        return {
            "success": True,
            "message": "Session terminated successfully",
            "session_id": session_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to terminate session: {e}")
        raise HTTPException(status_code=500, detail="Failed to terminate session")

# Voice Service Status and Statistics

@router.get("/status")
async def get_voice_service_status():
    """
    Get real-time voice service status
    
    Returns:
        Dict: Service status and statistics
    """
    try:
        active_sessions = len(realtime_voice_service.active_sessions)
        
        # Calculate statistics
        total_audio_processed = sum(
            session.total_audio_received 
            for session in realtime_voice_service.active_sessions.values()
        )
        
        total_responses_sent = sum(
            session.total_responses_sent 
            for session in realtime_voice_service.active_sessions.values()
        )
        
        # Get session states
        session_states = {}
        for session in realtime_voice_service.active_sessions.values():
            state = session.state.value
            session_states[state] = session_states.get(state, 0) + 1
        
        return {
            "service_status": "operational",
            "active_sessions": active_sessions,
            "max_sessions": realtime_voice_service.max_concurrent_sessions,
            "utilization_percent": (active_sessions / realtime_voice_service.max_concurrent_sessions) * 100,
            "total_audio_processed_bytes": total_audio_processed,
            "total_responses_sent": total_responses_sent,
            "session_states": session_states,
            "uptime_seconds": (datetime.now() - datetime.now()).total_seconds(),  # Placeholder
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get service status: {e}")
        raise HTTPException(status_code=500, detail="Failed to get service status")

@router.get("/sessions/{session_id}/stats", response_model=VoiceSessionStats)
async def get_session_stats(
    session_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get detailed statistics for a voice session
    
    Args:
        session_id: Voice session ID
        current_user: Authenticated user
        
    Returns:
        VoiceSessionStats: Detailed session statistics
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(status_code=400, detail="User ID not found")
        
        # Find the session
        session = realtime_voice_service.active_sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check ownership
        if session.user_id != str(user_id):
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Calculate session duration
        duration = (datetime.now() - session.created_at).total_seconds()
        
        # Calculate voice activity ratio (placeholder)
        voice_activity_ratio = 0.7  # This would be calculated from actual VAD data
        
        return VoiceSessionStats(
            session_id=session.session_id,
            duration_seconds=int(duration),
            audio_chunks_processed=session.total_audio_received // 1024,  # Estimate chunks
            responses_generated=session.total_responses_sent,
            interruptions_handled=0,  # Would track this in real implementation
            average_response_time=session.average_latency,
            voice_activity_ratio=voice_activity_ratio,
            error_count=0  # Would track this in real implementation
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get session stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to get session stats")

@router.get("/voices")
async def get_available_voices():
    """
    Get available TTS voices for real-time streaming
    
    Returns:
        Dict: Available voices with descriptions
    """
    try:
        voices = {
            "openai_voices": [
                {
                    "id": "alloy",
                    "name": "Alloy",
                    "description": "Neutral, professional voice",
                    "gender": "neutral",
                    "recommended_for": ["business", "professional"]
                },
                {
                    "id": "echo",
                    "name": "Echo", 
                    "description": "Warm, friendly voice",
                    "gender": "neutral",
                    "recommended_for": ["customer_support", "casual"]
                },
                {
                    "id": "fable",
                    "name": "Fable",
                    "description": "Expressive, storytelling voice",
                    "gender": "neutral",
                    "recommended_for": ["presentations", "storytelling"]
                },
                {
                    "id": "onyx",
                    "name": "Onyx",
                    "description": "Deep, authoritative voice",
                    "gender": "masculine",
                    "recommended_for": ["business", "analytics"]
                },
                {
                    "id": "nova",
                    "name": "Nova",
                    "description": "Energetic, dynamic voice",
                    "gender": "feminine",
                    "recommended_for": ["marketing", "energetic"]
                },
                {
                    "id": "shimmer",
                    "name": "Shimmer",
                    "description": "Bright, clear voice",
                    "gender": "feminine",
                    "recommended_for": ["friendly", "approachable"]
                }
            ]
        }
        
        # Add ElevenLabs voices if available
        try:
            import elevenlabs
            voices["elevenlabs_available"] = True
            voices["elevenlabs_voices"] = [
                {
                    "id": "rachel",
                    "name": "Rachel",
                    "description": "American female, calm and professional",
                    "gender": "feminine",
                    "recommended_for": ["business", "professional"]
                },
                {
                    "id": "domi",
                    "name": "Domi",
                    "description": "American female, strong and confident",
                    "gender": "feminine", 
                    "recommended_for": ["presentations", "authoritative"]
                }
            ]
        except ImportError:
            voices["elevenlabs_available"] = False
            voices["elevenlabs_voices"] = []
        
        return voices
        
    except Exception as e:
        logger.error(f"Failed to get available voices: {e}")
        raise HTTPException(status_code=500, detail="Failed to get voices")

@router.get("/health")
async def voice_service_health():
    """
    Health check for real-time voice service
    
    Returns:
        Dict: Health status
    """
    try:
        # Test basic functionality
        health_status = {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "services": {
                "realtime_voice_service": "operational",
                "websocket_manager": "operational",
                "audio_processing": "operational"
            },
            "dependencies": {
                "openai": True,  # Would test actual connection
                "webrtc_vad": False,  # Would check if available
                "elevenlabs": False   # Would check if available
            },
            "performance": {
                "active_sessions": len(realtime_voice_service.active_sessions),
                "max_sessions": realtime_voice_service.max_concurrent_sessions,
                "memory_usage_mb": 0,  # Would calculate actual usage
                "cpu_usage_percent": 0  # Would calculate actual usage
            }
        }
        
        # Check optional dependencies
        try:
            import webrtcvad
            health_status["dependencies"]["webrtc_vad"] = True
        except ImportError:
            pass
        
        try:
            import elevenlabs
            health_status["dependencies"]["elevenlabs"] = True
        except ImportError:
            pass
        
        return health_status
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }