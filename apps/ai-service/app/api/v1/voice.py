"""
Voice Assistant API Endpoints

REST API for voice processing, speech-to-speech queries, and voice business intelligence.
"""

from datetime import datetime, timedelta
import logging
import base64
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, Header
from fastapi.responses import Response, StreamingResponse
import io

from app.core.auth import get_current_user, require_role, TokenData
from app.models.user import UserRole
from app.models.business import VoiceQuery
from app.services.voice_assistant import voice_assistant_service
from app.services.business_ai_service import business_ai_service

router = APIRouter()
logger = logging.getLogger(__name__)

# Require admin or owner role for voice assistant
get_voice_user = require_role([UserRole.ADMIN, UserRole.OWNER])

@router.post("/query")
async def process_voice_query(
    audio_file: UploadFile = File(..., description="Audio file containing voice query"),
    voice_preference: str = Form("alloy", description="Preferred TTS voice for response"),
    conversation_id: Optional[str] = Form(None, description="Conversation ID to maintain history"),
    authorization: Optional[str] = Header(None, description="Bearer token for authentication"),
    # current_user: TokenData = Depends(get_voice_user)  # Removed auth for testing
):
    """
    Process complete voice query: speech-to-text, AI analysis, text-to-speech (no auth for testing)
    
    Args:
        audio_file: Audio file with business query
        voice_preference: TTS voice preference
        
    Returns:
        VoiceQuery: Complete voice processing result
    """
    try:
        # Validate file type
        if not audio_file.content_type or not audio_file.content_type.startswith("audio/"):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Please upload an audio file."
            )
        
        # Extract audio format from content type
        audio_format = audio_file.content_type.split("/")[-1]
        if audio_format not in ["wav", "mp3", "m4a", "ogg", "webm"]:
            audio_format = "wav"  # Default fallback
        
        # Read audio data
        audio_data = await audio_file.read()
        
        if len(audio_data) == 0:
            raise HTTPException(
                status_code=400,
                detail="Empty audio file received"
            )
        
        # Extract admin token from Authorization header
        admin_token = None
        logger.info(f"🔍 VOICE DEBUG: Received authorization header: {authorization}")
        if authorization and authorization.startswith("Bearer "):
            admin_token = authorization[7:]  # Remove "Bearer " prefix
            logger.info(f"🔍 VOICE DEBUG: Extracted admin_token: {admin_token[:20]}...")
        else:
            logger.warning("🔍 VOICE DEBUG: No valid authorization header found")
        
        # Process voice query with voice preference
        user_id = "demo_user"  # Use demo user for testing
        voice_query = await voice_assistant_service.process_voice_query(
            audio_data=audio_data,
            user_id=user_id,
            audio_format=audio_format,
            voice_preference=voice_preference,
            conversation_id=conversation_id,
            admin_token=admin_token
        )
        
        # Ensure no binary data in response - clean the object for JSON serialization
        voice_query_dict = voice_query.dict()
        
        # Comprehensive binary data cleaning function
        def clean_voice_query_data(data):
            """Recursively clean voice query data to ensure JSON serializability"""
            if isinstance(data, dict):
                return {k: clean_voice_query_data(v) for k, v in data.items()}
            elif isinstance(data, list):
                return [clean_voice_query_data(item) for item in data]
            elif isinstance(data, bytes):
                return base64.b64encode(data).decode('utf-8')
            elif data is None:
                return None
            else:
                try:
                    # Ensure it's JSON serializable
                    import json
                    json.dumps(data)
                    return data
                except (TypeError, ValueError):
                    return str(data)
        
        # Clean the entire voice query dictionary
        cleaned_voice_query = clean_voice_query_data(voice_query_dict)
        
        return cleaned_voice_query
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice query processing failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process voice query: {str(e)}"
        )

@router.post("/transcribe")
async def transcribe_audio(
    audio_file: UploadFile = File(..., description="Audio file to transcribe"),
    # current_user: TokenData = Depends(get_voice_user)  # Removed auth for testing
):
    """
    Transcribe audio to text only (no AI processing) - no auth for testing
    
    Args:
        audio_file: Audio file to transcribe
        
    Returns:
        Dict: Transcription result
    """
    try:
        # Validate and read audio
        if not audio_file.content_type or not audio_file.content_type.startswith("audio/"):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Please upload an audio file."
            )
        
        audio_format = audio_file.content_type.split("/")[-1]
        audio_data = await audio_file.read()
        
        # Get audio information
        audio_info = await voice_assistant_service.get_audio_info(audio_data, audio_format)
        
        # Transcribe audio
        transcription = await voice_assistant_service._transcribe_audio(audio_data, audio_format)
        
        user_id = "demo_user"  # Use demo user for testing
        return {
            "transcription": transcription,
            "audio_info": audio_info,
            "user_id": user_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Audio transcription failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to transcribe audio: {str(e)}"
        )

@router.post("/synthesize")
async def synthesize_speech(
    text: str = Form(..., description="Text to convert to speech"),
    voice: str = Form("alloy", description="Voice to use for synthesis"),
    # current_user: TokenData = Depends(get_voice_user)  # Removed auth for testing
):
    """
    Convert text to speech (no auth for testing)
    
    Args:
        text: Text to synthesize
        voice: Voice model to use
        
    Returns:
        Response: Audio file (MP3 format)
    """
    try:
        if not text or len(text.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="Text cannot be empty"
            )
        
        if len(text) > 4000:
            raise HTTPException(
                status_code=400,
                detail="Text too long. Maximum 4000 characters."
            )
        
        # Synthesize speech
        audio_data = await voice_assistant_service._synthesize_speech(text, voice)
        
        if not audio_data:
            raise HTTPException(
                status_code=500,
                detail="Speech synthesis failed"
            )
        
        # Return audio as streaming response
        return StreamingResponse(
            io.BytesIO(audio_data),
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "attachment; filename=speech.mp3",
                "Content-Length": str(len(audio_data))
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Speech synthesis failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to synthesize speech: {str(e)}"
        )

@router.get("/voices")
async def get_available_voices(
    # current_user: TokenData = Depends(get_voice_user)  # Removed auth for testing
):
    """
    Get list of available TTS voices (no auth for testing)
    
    Returns:
        List: Available voices
    """
    try:
        voices = await voice_assistant_service.get_available_voices()
        
        return {
            "voices": voices,
            "default_voice": "alloy",
            "recommended_voices": {
                "business": "onyx",  # Deep, authoritative
                "friendly": "nova",  # Energetic, dynamic
                "professional": "alloy"  # Neutral, professional
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get voices: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get available voices: {str(e)}"
        )

@router.get("/audio-response/{query_id}")
async def get_voice_response_audio(
    query_id: str,
    # current_user: TokenData = Depends(get_voice_user)  # Removed auth for testing
):
    """
    Get audio response for a processed voice query (no auth for testing)
    
    Args:
        query_id: Voice query ID
        
    Returns:
        Response: Audio file
    """
    try:
        # Get voice query from database
        from app.config.database import get_mongodb
        
        mongodb = await get_mongodb()
        user_id = "demo_user"  # Use demo user for testing
        voice_query_data = await mongodb.voice_queries.find_one({
            "query_id": query_id,
            "user_id": user_id
        })
        
        if not voice_query_data:
            raise HTTPException(
                status_code=404,
                detail="Voice query not found"
            )
        
        response_audio = voice_query_data.get("response_audio")
        if not response_audio:
            raise HTTPException(
                status_code=404,
                detail="Audio response not available"
            )
        
        # Decode base64 audio data
        try:
            audio_bytes = base64.b64decode(response_audio)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to decode audio data: {str(e)}"
            )
        
        return StreamingResponse(
            io.BytesIO(audio_bytes),
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": f"attachment; filename=response_{query_id}.mp3"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get voice response: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get voice response: {str(e)}"
        )

@router.get("/history")
async def get_voice_query_history(
    limit: int = Query(20, ge=1, le=100, description="Number of queries to return"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    # current_user: TokenData = Depends(get_voice_user)  # Removed auth for testing
):
    """
    Get voice query history for user (no auth for testing)
    
    Args:
        limit: Number of queries to return
        offset: Offset for pagination
        
    Returns:
        Dict: Voice query history
    """
    try:
        from app.config.database import get_mongodb
        
        mongodb = await get_mongodb()
        
        # Get voice queries for user
        user_id = "demo_user"  # Use demo user for testing
        voice_queries = await mongodb.voice_queries.find(
            {"user_id": user_id}
        ).sort("created_at", -1).skip(offset).limit(limit).to_list(length=limit)
        
        # Count total queries
        total_queries = await mongodb.voice_queries.count_documents(
            {"user_id": user_id}
        )
        
        # Remove audio data from response (too large)
        for query in voice_queries:
            query.pop("response_audio", None)
            query.pop("audio_data", None)
        
        return {
            "voice_queries": voice_queries,
            "total_queries": total_queries,
            "limit": limit,
            "offset": offset,
            "has_more": offset + limit < total_queries
        }
        
    except Exception as e:
        logger.error(f"Failed to get voice history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get voice query history: {str(e)}"
        )

@router.post("/validate-audio")
async def validate_audio_file(
    audio_file: UploadFile = File(..., description="Audio file to validate"),
    # current_user: TokenData = Depends(get_voice_user)  # Removed auth for testing
):
    """
    Validate audio file format and quality (no auth for testing)
    
    Args:
        audio_file: Audio file to validate
        
    Returns:
        Dict: Validation result
    """
    try:
        # Read audio data
        audio_data = await audio_file.read()
        declared_format = audio_file.content_type.split("/")[-1] if audio_file.content_type else "unknown"
        
        # Validate format
        format_valid = await voice_assistant_service.validate_audio_format(
            audio_data, declared_format
        )
        
        # Get audio information
        audio_info = await voice_assistant_service.get_audio_info(
            audio_data, declared_format
        )
        
        # Check quality requirements
        quality_checks = {
            "format_valid": format_valid,
            "size_ok": len(audio_data) <= voice_assistant_service.max_audio_size,
            "duration_ok": audio_info.get("duration_seconds", 0) <= voice_assistant_service.max_audio_duration,
            "sample_rate_ok": audio_info.get("sample_rate", 0) >= 8000,  # Minimum for speech
            "not_empty": len(audio_data) > 0
        }
        
        all_checks_passed = all(quality_checks.values())
        
        return {
            "valid": all_checks_passed,
            "audio_info": audio_info,
            "quality_checks": quality_checks,
            "recommendations": [
                "Use WAV or MP3 format for best results",
                "Keep audio under 5 minutes for optimal processing",
                "Ensure clear speech without background noise",
                "Use sample rate of 16kHz or higher"
            ] if not all_checks_passed else []
        }
        
    except Exception as e:
        logger.error(f"Audio validation failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to validate audio: {str(e)}"
        )

@router.get("/stats")
async def get_voice_assistant_stats(
    # current_user: TokenData = Depends(get_voice_user)  # Removed auth for testing
):
    """
    Get voice assistant usage statistics (no auth for testing)
    
    Returns:
        Dict: Usage statistics
    """
    try:
        from app.config.database import get_mongodb
        from datetime import datetime, timedelta
        
        mongodb = await get_mongodb()
        
        # Get statistics for the last 30 days
        user_id = "demo_user"  # Use demo user for testing
        thirty_days_ago = datetime.now() - timedelta(days=30)
        
        # Count queries
        total_queries = await mongodb.voice_queries.count_documents({
            "user_id": user_id
        })
        
        recent_queries = await mongodb.voice_queries.count_documents({
            "user_id": user_id,
            "created_at": {"$gte": thirty_days_ago}
        })
        
        # Calculate average processing time
        pipeline = [
            {"$match": {
                "user_id": user_id,
                "processing_time": {"$exists": True}
            }},
            {"$group": {
                "_id": None,
                "avg_processing_time": {"$avg": "$processing_time"},
                "total_processing_time": {"$sum": "$processing_time"}
            }}
        ]
        
        processing_stats = await mongodb.voice_queries.aggregate(pipeline).to_list(length=1)
        avg_processing_time = processing_stats[0]["avg_processing_time"] if processing_stats else 0
        
        # Get query type distribution
        type_pipeline = [
            {"$match": {"user_id": user_id}},
            {"$group": {
                "_id": "$query_type",
                "count": {"$sum": 1}
            }}
        ]
        
        query_types = await mongodb.voice_queries.aggregate(type_pipeline).to_list(length=None)
        
        return {
            "user_id": user_id,
            "total_voice_queries": total_queries,
            "recent_queries_30d": recent_queries,
            "avg_processing_time_seconds": round(avg_processing_time, 2),
            "query_type_distribution": {
                item["_id"]: item["count"] for item in query_types
            },
            "supported_formats": voice_assistant_service.supported_formats,
            "max_audio_duration": voice_assistant_service.max_audio_duration,
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get voice stats: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get voice assistant statistics: {str(e)}"
        )

@router.get("/health")
async def voice_assistant_health():
    """
    Voice assistant service health check
    
    Returns:
        Dict: Health status
    """
    try:
        # Test basic functionality
        test_text = "Health check test"
        test_audio = await voice_assistant_service._synthesize_speech(test_text, "alloy")
        
        return {
            "status": "healthy",
            "services": {
                "voice_assistant": "operational",
                "speech_synthesis": "working" if test_audio else "failed",
                "openai_whisper": "available",
                "openai_tts": "available"
            },
            "capabilities": [
                "speech_to_text",
                "text_to_speech", 
                "business_query_analysis",
                "voice_business_intelligence"
            ],
            "supported_formats": voice_assistant_service.supported_formats,
            "max_audio_duration": voice_assistant_service.max_audio_duration,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@router.get("/settings")
async def get_voice_settings(
    # current_user: TokenData = Depends(get_voice_user)  # Removed auth for testing
):
    """
    Get user's voice assistant settings (no auth for testing)
    
    Returns:
        Dict: User's voice settings
    """
    try:
        from app.config.database import get_mongodb
        
        mongodb = await get_mongodb()
        
        # Get user's voice settings
        user_id = "demo_user"  # Use demo user for testing
        user_settings = await mongodb.user_voice_settings.find_one({
            "user_id": user_id
        })
        
        # Default settings if none exist
        if not user_settings:
            default_settings = {
                "user_id": user_id,
                "preferred_voice": "alloy",
                "speech_speed": 1.0,
                "auto_play_responses": True,
                "voice_input_timeout": 5,
                "background_noise_reduction": True,
                "response_language": "en",
                "voice_activation_enabled": False,
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            # Save default settings
            await mongodb.user_voice_settings.insert_one(default_settings)
            return default_settings
        
        # Convert ObjectId to string for JSON serialization
        if user_settings and "_id" in user_settings:
            user_settings["_id"] = str(user_settings["_id"])
        
        return user_settings
        
    except Exception as e:
        logger.error(f"Failed to get voice settings: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get voice settings: {str(e)}"
        )

@router.put("/settings")
async def update_voice_settings(
    preferred_voice: str = Form("alloy", description="Preferred TTS voice"),
    speech_speed: float = Form(1.0, ge=0.5, le=2.0, description="Speech speed multiplier"),
    auto_play_responses: bool = Form(True, description="Auto-play voice responses"),
    voice_input_timeout: int = Form(5, ge=1, le=30, description="Voice input timeout in seconds"),
    background_noise_reduction: bool = Form(True, description="Enable background noise reduction"),
    response_language: str = Form("en", description="Response language code"),
    voice_activation_enabled: bool = Form(False, description="Enable voice activation"),
    # current_user: TokenData = Depends(get_voice_user)  # Removed auth for testing
):
    """
    Update user's voice assistant settings
    
    Args:
        preferred_voice: Preferred TTS voice
        speech_speed: Speech speed multiplier
        auto_play_responses: Auto-play voice responses
        voice_input_timeout: Voice input timeout
        background_noise_reduction: Enable noise reduction
        response_language: Response language
        voice_activation_enabled: Enable voice activation
        current_user: Authenticated user
        
    Returns:
        Dict: Updated voice settings
    """
    try:
        from app.config.database import get_mongodb
        
        mongodb = await get_mongodb()
        
        # Validate voice selection
        available_voices = await voice_assistant_service.get_available_voices()
        valid_voices = [v.get("voice", v.get("name", "")).lower() for v in available_voices]
        
        if preferred_voice.lower() not in valid_voices and preferred_voice not in ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid voice selection. Available voices: {valid_voices}"
            )
        
        # Update settings
        user_id = "demo_user"  # Use demo user for testing
        updated_settings = {
            "user_id": user_id,
            "preferred_voice": preferred_voice,
            "speech_speed": speech_speed,
            "auto_play_responses": auto_play_responses,
            "voice_input_timeout": voice_input_timeout,
            "background_noise_reduction": background_noise_reduction,
            "response_language": response_language,
            "voice_activation_enabled": voice_activation_enabled,
            "updated_at": datetime.now()
        }
        
        # Upsert settings
        user_id = "demo_user"  # Use demo user for testing
        await mongodb.user_voice_settings.update_one(
            {"user_id": user_id},
            {"$set": updated_settings, "$setOnInsert": {"created_at": datetime.now()}},
            upsert=True
        )
        
        return {
            "message": "Voice settings updated successfully",
            "settings": updated_settings
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update voice settings: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update voice settings: {str(e)}"
        )

@router.post("/audio-to-text")
async def process_audio_to_text(
    audio_file: UploadFile = File(..., description="Audio file to process"),
    conversation_id: str = Form(None, description="Conversation ID to maintain history"),
    authorization: Optional[str] = Header(None, description="Bearer token for authentication"),
    # current_user: TokenData = Depends(get_voice_user)  # Removed auth for testing
):
    """
    Process audio to text response: speech-to-text, AI analysis, return text (no TTS)
    
    Args:
        audio_file: Audio file containing query
        
    Returns:
        Dict: Text response with transcription and AI analysis
    """
    try:
        # Validate file type
        if not audio_file.content_type or not audio_file.content_type.startswith("audio/"):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Please upload an audio file."
            )
        
        # Extract audio format from content type
        audio_format = audio_file.content_type.split("/")[-1]
        if audio_format not in ["wav", "mp3", "m4a", "ogg", "webm"]:
            audio_format = "wav"  # Default fallback
        
        # Read audio data
        audio_data = await audio_file.read()
        
        if len(audio_data) == 0:
            raise HTTPException(
                status_code=400,
                detail="Empty audio file received"
            )
        
        # Extract admin token from Authorization header
        admin_token = None
        logger.info(f"🔍 VOICE DEBUG: Received authorization header: {authorization}")
        if authorization and authorization.startswith("Bearer "):
            admin_token = authorization[7:]  # Remove "Bearer " prefix
            logger.info(f"🔍 VOICE DEBUG: Extracted admin_token: {admin_token[:20]}...")
        else:
            logger.warning("🔍 VOICE DEBUG: No valid authorization header found")
        
        # Process audio through transcription and AI analysis
        user_id = "demo_user"  # Use demo user for testing
        
        # Step 1: Transcribe audio (ensure no binary data leaks into response)
        # Important: Clear audio_data from memory to prevent any binary data leakage
        audio_data_length = len(audio_data)
        
        try:
            transcription_result = await voice_assistant_service._transcribe_audio(audio_data, audio_format)
            transcribed_text = transcription_result.get("text", "")
            
            # Immediately clear audio data from memory
            del audio_data
            
            # Clean transcription result to ensure no binary data
            cleaned_transcription = {
                "text": str(transcribed_text) if transcribed_text else "",
                "confidence": float(transcription_result.get("confidence", 0.0)),
                "language": str(transcription_result.get("language", "en")),
                "duration": float(transcription_result.get("duration", 0.0))
            }
        except Exception as transcription_error:
            # Clear audio data even if transcription fails (it may already be deleted above)
            audio_data = None
            logger.error(f"Transcription failed: {str(transcription_error)}")
            return {
                "transcribed_text": "",
                "response_text": "I couldn't process the audio transcription. Please try with a different audio file.",
                "conversation_id": str(conversation_id) if conversation_id else None,
                "query_analysis": {
                    "query_type": None,
                    "confidence": 0.0,
                    "parameters": {"transcription_error": str(transcription_error)}
                },
                "transcription_details": {
                    "confidence": 0.0,
                    "language": "en",
                    "duration": 0.0
                },
                "user_id": str(user_id),
                "error": "transcription_failed"
            }
        
        if not transcribed_text or transcribed_text.strip() == "":
            # Handle empty transcription gracefully
            response_text = "I couldn't hear any clear speech in that audio. Could you please try recording again? Make sure you're speaking clearly and there's minimal background noise."
            
            return {
                "transcribed_text": transcribed_text or "",
                "response_text": response_text,
                "conversation_id": str(conversation_id) if conversation_id else None,
                "query_analysis": {
                    "query_type": None,
                    "confidence": 0.0,
                    "parameters": {"empty_transcription": True}
                },
                "transcription_details": {
                    "confidence": cleaned_transcription.get("confidence", 0.0),
                    "language": cleaned_transcription.get("language", "en"),
                    "duration": cleaned_transcription.get("duration", 0.0)
                },
                "user_id": user_id
            }
        
        # Step 2: Use business AI service for AI processing
        try:
            from app.services.business_ai_service import business_ai_service
            
            # Process with business AI service using the same conversation_id as text endpoint
            # This ensures the same AI assistant with same conversation history
            ai_response = await business_ai_service.process_business_query(
                owner_id=user_id,
                message=transcribed_text,
                conversation_id=conversation_id,  # Use the provided conversation_id
                admin_token=admin_token  # Pass the extracted admin token
            )
            
            # Extract response text
            response_text = ai_response.content
            
            # Create query analysis from AI response
            query_analysis = {
                "query_type": ai_response.user_intent,
                "confidence": 0.9,  # High confidence since we got a response
                "parameters": {
                    "function_calls": [call.dict() for call in ai_response.function_calls] if ai_response.function_calls else [],
                    "tokens_used": ai_response.tokens_used,
                    "processing_time": ai_response.processing_time
                }
            }
            
            # Get the conversation_id from the AI response (it might be generated if None was passed)
            conversation_id = ai_response.conversation_id
            
        except Exception as processing_error:
            logger.error(f"Business AI processing failed: {str(processing_error)}")
            response_text = "I encountered an error analyzing your request. Please try asking your question in a different way."
            query_analysis = {
                "query_type": "error",
                "confidence": 0.0,
                "parameters": {"error": str(processing_error)}
            }
            # conversation_id remains as it was passed in (could be None)
        
        # Ensure all response data is properly typed and contains no binary data
        def clean_response_data(data):
            """Recursively clean response data to ensure JSON serializability"""
            if isinstance(data, dict):
                return {k: clean_response_data(v) for k, v in data.items()}
            elif isinstance(data, list):
                return [clean_response_data(item) for item in data]
            elif isinstance(data, bytes):
                return base64.b64encode(data).decode('utf-8')
            elif data is None:
                return None
            else:
                return str(data)
        
        raw_response = {
            "transcribed_text": str(transcribed_text),
            "response_text": str(response_text),
            "conversation_id": str(conversation_id) if conversation_id else None,  # Include conversation_id in response
            "query_analysis": {
                "query_type": str(query_analysis.get("query_type")) if query_analysis.get("query_type") else None,
                "confidence": float(query_analysis.get("parameters", {}).get("confidence", 0.0)),
                "parameters": query_analysis.get("parameters", {})
            },
            "transcription_details": {
                "confidence": float(cleaned_transcription.get("confidence", 0.0)),
                "language": str(cleaned_transcription.get("language", "en")),
                "duration": float(cleaned_transcription.get("duration", 0.0))
            },
            "user_id": str(user_id)
        }
        
        # Clean the entire response to ensure no binary data
        return clean_response_data(raw_response)
        
    except HTTPException:
        raise
    except ValueError as e:
        # Handle audio validation errors gracefully
        logger.warning(f"Audio validation failed: {str(e)}")
        return {
            "transcribed_text": "",
            "response_text": f"Audio validation failed: {str(e)}. Please try uploading a different audio file.",
            "conversation_id": str(conversation_id) if conversation_id else None,
            "query_analysis": {
                "query_type": None,
                "confidence": 0.0,
                "parameters": {"validation_error": str(e)}
            },
            "transcription_details": {
                "confidence": 0.0,
                "language": "en",
                "duration": 0.0
            },
            "user_id": user_id,
            "error": "audio_validation_failed"
        }
    except Exception as e:
        logger.error(f"Audio to text processing failed: {str(e)}")
        return {
            "transcribed_text": "",
            "response_text": "I encountered an error processing your audio. Please try again with a different audio file.",
            "conversation_id": str(conversation_id) if conversation_id else None,
            "query_analysis": {
                "query_type": None,
                "confidence": 0.0,
                "parameters": {"processing_error": str(e)}
            },
            "transcription_details": {
                "confidence": 0.0,
                "language": "en", 
                "duration": 0.0
            },
            "user_id": user_id,
            "error": "processing_failed"
        }

@router.post("/test-voice")
async def test_voice_settings(
    text: str = Form("Hello, this is a voice test.", description="Text to test with"),
    voice: str = Form("alloy", description="Voice to test"),
    # current_user: TokenData = Depends(get_voice_user)  # Removed auth for testing
):
    """
    Test voice settings with sample text (no auth for testing)
    
    Args:
        text: Text to synthesize for testing
        voice: Voice to test
        
    Returns:
        Response: Audio file for testing
    """
    try:
        if len(text) > 200:
            raise HTTPException(
                status_code=400,
                detail="Test text too long. Maximum 200 characters."
            )
        
        # Synthesize test audio
        audio_data = await voice_assistant_service._synthesize_speech(text, voice)
        
        if not audio_data:
            raise HTTPException(
                status_code=500,
                detail="Voice test failed"
            )
        
        # Return audio as streaming response
        return StreamingResponse(
            io.BytesIO(audio_data),
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": f"attachment; filename=voice_test_{voice}.mp3",
                "Content-Length": str(len(audio_data))
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice test failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Voice test failed: {str(e)}"
        )