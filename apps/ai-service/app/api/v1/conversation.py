"""
Enhanced Conversation API

ChatGPT-style conversation API with real-time status updates.
"""

import asyncio
import base64
import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from fastapi.responses import JSONResponse

from app.core.auth import get_current_user_id, require_role
from app.models.user import UserRole
from app.models.conversation import (
    VoiceConversationRequest, ConversationResponse, ConversationStatus,
    AIThinkingUpdate, ConversationStep
)
from app.services.voice_assistant import voice_assistant_service
from app.services.business_intelligence import business_intelligence_service
from app.api.websocket.conversation import (
    notify_conversation_start, notify_listening_start, notify_audio_processing,
    notify_ai_thinking, notify_response_generation, notify_voice_synthesis,
    notify_conversation_ready, notify_conversation_complete, notify_conversation_error,
    conversation_manager
)

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/voice", response_model=ConversationResponse)
async def process_voice_conversation(
    audio_file: UploadFile = File(..., description="Voice input audio file"),
    conversation_id: Optional[str] = Form(None),
    session_id: Optional[str] = Form(None),
    preferred_voice: str = Form("alloy"),
    speech_speed: float = Form(1.0),
    enable_voice_response: bool = Form(True),
    response_style: str = Form("professional"),
    detail_level: str = Form("medium"),
    enable_real_time_updates: bool = Form(True),
    user_id: str = Depends(get_current_user_id)
):
    """
    Process voice conversation with real-time status updates
    
    This is the main endpoint for ChatGPT-style voice conversations.
    Provides real-time updates via WebSocket during processing.
    """
    start_time = datetime.now()
    
    try:
        # Generate conversation ID if not provided
        if not conversation_id:
            import uuid
            conversation_id = str(uuid.uuid4())
        
        # Initialize conversation tracking
        if enable_real_time_updates:
            await notify_conversation_start(user_id, conversation_id, session_id)
        
        # Step 1: Validate and read audio file
        if enable_real_time_updates:
            await notify_listening_start(conversation_id)
        
        # Validate audio file
        if not audio_file.content_type or not audio_file.content_type.startswith("audio/"):
            error_msg = "Invalid file type. Please upload an audio file."
            if enable_real_time_updates:
                await notify_conversation_error(conversation_id, error_msg)
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Read audio data
        audio_data = await audio_file.read()
        if len(audio_data) == 0:
            error_msg = "Empty audio file received"
            if enable_real_time_updates:
                await notify_conversation_error(conversation_id, error_msg)
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Extract audio format
        audio_format = audio_file.content_type.split("/")[-1]
        if audio_format not in ["wav", "mp3", "m4a", "ogg", "webm"]:
            audio_format = "wav"  # Default fallback
        
        # Step 2: Process audio (transcription)
        if enable_real_time_updates:
            await notify_audio_processing(conversation_id, 0.0)
        
        try:
            # Validate audio input
            await voice_assistant_service._validate_audio_input(audio_data, audio_format)
            
            if enable_real_time_updates:
                await notify_audio_processing(conversation_id, 0.3)
            
            # Transcribe audio
            transcription_result = await voice_assistant_service._transcribe_audio(audio_data, audio_format)
            transcribed_text = transcription_result["text"]
            transcription_confidence = transcription_result["confidence"]
            
            if enable_real_time_updates:
                await notify_audio_processing(conversation_id, 1.0)
            
            logger.info(f"Transcription complete: '{transcribed_text}' (confidence: {transcription_confidence})")
            
        except Exception as e:
            error_msg = f"Audio processing failed: {str(e)}"
            if enable_real_time_updates:
                await notify_conversation_error(conversation_id, error_msg)
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Step 3: AI Processing with thinking updates
        if enable_real_time_updates:
            # Start AI thinking
            thinking_update = AIThinkingUpdate(
                conversation_id=conversation_id,
                thinking_phase="analyzing",
                current_action="Analyzing your business query...",
                progress=0.0
            )
            await notify_ai_thinking(conversation_id, thinking_update)
        
        try:
            # Analyze business query
            query_analysis = await voice_assistant_service._analyze_business_query(transcribed_text)
            
            if enable_real_time_updates:
                thinking_update.thinking_phase = "searching"
                thinking_update.current_action = "Accessing business data..."
                thinking_update.progress = 0.3
                thinking_update.functions_in_progress = ["get_business_data"]
                await notify_ai_thinking(conversation_id, thinking_update)
            
            # Process business intelligence query if type detected
            ai_response = None
            business_data = {}
            
            if query_analysis.get("query_type"):
                from app.models.business import BusinessQuery
                
                business_query = BusinessQuery(
                    user_id=user_id,
                    query_text=transcribed_text,
                    query_type=query_analysis["query_type"],
                    parameters=query_analysis.get("parameters", {})
                )
                
                if enable_real_time_updates:
                    thinking_update.thinking_phase = "calculating"
                    thinking_update.current_action = "Processing business intelligence..."
                    thinking_update.progress = 0.6
                    thinking_update.functions_completed = ["get_business_data"]
                    thinking_update.functions_in_progress = ["analyze_data", "generate_insights"]
                    await notify_ai_thinking(conversation_id, thinking_update)
                
                # Process with business intelligence service
                ai_response = await business_intelligence_service.process_business_query(
                    business_query, user_id
                )
                
                # Extract business data for response
                if hasattr(ai_response, 'charts_data'):
                    business_data["charts_data"] = ai_response.charts_data
                if hasattr(ai_response, 'recommendations'):
                    business_data["recommendations"] = ai_response.recommendations
                if hasattr(ai_response, 'key_findings'):
                    business_data["action_items"] = ai_response.key_findings
            
            if enable_real_time_updates:
                thinking_update.thinking_phase = "generating"
                thinking_update.current_action = "Generating personalized response..."
                thinking_update.progress = 0.9
                thinking_update.functions_completed = ["get_business_data", "analyze_data", "generate_insights"]
                thinking_update.functions_in_progress = ["format_response"]
                await notify_ai_thinking(conversation_id, thinking_update)
            
            # Generate voice response text
            if ai_response:
                response_text = await voice_assistant_service._generate_voice_response(ai_response)
            else:
                response_text = "I understand you're asking about your business. Let me help you with that information."
            
            if enable_real_time_updates:
                thinking_update.progress = 1.0
                thinking_update.functions_completed.append("format_response")
                thinking_update.functions_in_progress = []
                await notify_ai_thinking(conversation_id, thinking_update)
            
        except Exception as e:
            error_msg = f"AI processing failed: {str(e)}"
            logger.error(error_msg)
            response_text = "I apologize, but I encountered an issue processing your request. Please try again."
            
            if enable_real_time_updates:
                await notify_conversation_error(conversation_id, error_msg)
        
        # Step 4: Voice Synthesis (if enabled)
        voice_response_audio = None
        voice_response_duration = None
        voice_quality = None
        
        if enable_voice_response:
            if enable_real_time_updates:
                await notify_voice_synthesis(conversation_id, 0.0)
            
            try:
                # Synthesize speech
                audio_data = await voice_assistant_service._synthesize_speech(
                    response_text, 
                    preferred_voice
                )
                
                if audio_data:
                    # Encode as base64 for JSON response
                    voice_response_audio = base64.b64encode(audio_data).decode('utf-8')
                    voice_response_duration = len(response_text) / 150.0  # Rough estimate
                    voice_quality = "high"
                    
                    if enable_real_time_updates:
                        await notify_voice_synthesis(conversation_id, 1.0)
                else:
                    logger.warning("Voice synthesis returned empty audio")
                    voice_quality = "failed"
                
            except Exception as e:
                logger.error(f"Voice synthesis failed: {str(e)}")
                voice_quality = "failed"
        
        # Step 5: Prepare final response
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Create processing steps summary
        processing_steps = [
            ConversationStep(
                step_name="audio_processing",
                status=ConversationStatus.COMPLETE,
                started_at=start_time,
                completed_at=start_time,
                duration=0.5,
                progress_percentage=100.0
            ),
            ConversationStep(
                step_name="ai_thinking",
                status=ConversationStatus.COMPLETE,
                started_at=start_time,
                completed_at=start_time,
                duration=processing_time * 0.7,
                progress_percentage=100.0
            ),
            ConversationStep(
                step_name="voice_synthesis",
                status=ConversationStatus.COMPLETE,
                started_at=start_time,
                completed_at=start_time,
                duration=processing_time * 0.3,
                progress_percentage=100.0
            )
        ]
        
        # Create conversation response
        conversation_response = ConversationResponse(
            conversation_id=conversation_id,
            session_id=session_id or "default",
            transcribed_text=transcribed_text,
            transcription_confidence=transcription_confidence,
            response_text=response_text,
            response_type="business_intelligence",
            ai_confidence=0.9,
            voice_response_audio=voice_response_audio,
            voice_response_duration=voice_response_duration,
            voice_quality=voice_quality,
            processing_steps=processing_steps,
            total_processing_time=processing_time,
            functions_called=["transcribe_audio", "analyze_query", "generate_response", "synthesize_speech"],
            data_accessed=["laravel_api", "business_intelligence"],
            **business_data
        )
        
        # Step 6: Notify completion
        if enable_real_time_updates:
            await notify_conversation_ready(conversation_id, conversation_response.dict())
            await notify_conversation_complete(conversation_id, conversation_response.dict())
        
        logger.info(f"Voice conversation completed in {processing_time:.2f}s")
        return conversation_response
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = f"Conversation processing failed: {str(e)}"
        logger.error(error_msg)
        
        if enable_real_time_updates:
            await notify_conversation_error(conversation_id, error_msg)
        
        raise HTTPException(status_code=500, detail=error_msg)

@router.post("/text", response_model=ConversationResponse)
async def process_text_conversation(
    message: str = Form(...),
    conversation_id: Optional[str] = Form(None),
    session_id: Optional[str] = Form(None),
    enable_voice_response: bool = Form(False),
    preferred_voice: str = Form("alloy"),
    speech_speed: float = Form(1.0),
    response_style: str = Form("professional"),
    detail_level: str = Form("medium"),
    user_id: str = Depends(get_current_user_id)
):
    """
    Process text-only conversation with optional voice response
    
    For when users type instead of using voice input.
    """
    start_time = datetime.now()
    
    try:
        # Generate conversation ID if not provided
        if not conversation_id:
            import uuid
            conversation_id = str(uuid.uuid4())
        
        # Initialize conversation tracking
        await notify_conversation_start(user_id, conversation_id, session_id)
        
        # Start AI thinking
        thinking_update = AIThinkingUpdate(
            conversation_id=conversation_id,
            thinking_phase="analyzing",
            current_action="Analyzing your business query...",
            progress=0.0
        )
        await notify_ai_thinking(conversation_id, thinking_update)
        
        # Process business query
        query_analysis = await voice_assistant_service._analyze_business_query(message)
        
        thinking_update.thinking_phase = "searching"
        thinking_update.current_action = "Accessing business data..."
        thinking_update.progress = 0.5
        await notify_ai_thinking(conversation_id, thinking_update)
        
        # Generate response
        response_text = f"Based on your query '{message}', here's the business intelligence analysis..."
        
        # Voice synthesis if requested
        voice_response_audio = None
        voice_response_duration = None
        
        if enable_voice_response:
            await notify_voice_synthesis(conversation_id, 0.0)
            
            try:
                audio_data = await voice_assistant_service._synthesize_speech(response_text, preferred_voice)
                if audio_data:
                    voice_response_audio = base64.b64encode(audio_data).decode('utf-8')
                    voice_response_duration = len(response_text) / 150.0
                
                await notify_voice_synthesis(conversation_id, 1.0)
            except Exception as e:
                logger.error(f"Voice synthesis failed: {str(e)}")
        
        # Create response
        processing_time = (datetime.now() - start_time).total_seconds()
        
        conversation_response = ConversationResponse(
            conversation_id=conversation_id,
            session_id=session_id or "default",
            transcribed_text=None,
            transcription_confidence=None,
            response_text=response_text,
            response_type="business_intelligence",
            voice_response_audio=voice_response_audio,
            voice_response_duration=voice_response_duration,
            processing_steps=[],
            total_processing_time=processing_time,
            functions_called=["analyze_query", "generate_response"],
            data_accessed=["business_intelligence"]
        )
        
        await notify_conversation_complete(conversation_id, conversation_response.dict())
        
        return conversation_response
        
    except Exception as e:
        error_msg = f"Text conversation processing failed: {str(e)}"
        logger.error(error_msg)
        await notify_conversation_error(conversation_id, error_msg)
        raise HTTPException(status_code=500, detail=error_msg)

@router.get("/status/{conversation_id}")
async def get_conversation_status(
    conversation_id: str,
    user_id: str = Depends(get_current_user_id)
):
    """Get current status of a conversation"""
    conv_state = conversation_manager.get_conversation_state(conversation_id)
    
    if not conv_state:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    if conv_state.user_id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return {
        "conversation_id": conversation_id,
        "status": conv_state.current_status.value,
        "current_step": conv_state.current_step,
        "progress": conv_state.overall_progress,
        "processing_time": conv_state.total_processing_time,
        "error": conv_state.error,
        "last_updated": conv_state.last_updated.isoformat()
    }

@router.post("/retry/{conversation_id}")
async def retry_conversation(
    conversation_id: str,
    user_id: str = Depends(get_current_user_id)
):
    """Retry a failed conversation"""
    conv_state = conversation_manager.get_conversation_state(conversation_id)
    
    if not conv_state:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    if conv_state.user_id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if conv_state.current_status != ConversationStatus.ERROR:
        raise HTTPException(status_code=400, detail="Conversation is not in error state")
    
    # Reset conversation state for retry
    conv_state.current_status = ConversationStatus.IDLE
    conv_state.error = None
    conv_state.retry_count += 1
    conv_state.last_updated = datetime.now()
    
    await notify_conversation_start(user_id, conversation_id, conv_state.session_id)
    
    return {"message": "Conversation reset for retry", "retry_count": conv_state.retry_count}