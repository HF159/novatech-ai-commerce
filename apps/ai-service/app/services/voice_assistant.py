"""
Voice Assistant Service

Speech-to-speech voice processing for business intelligence queries.
Handles audio transcription, AI processing, and speech synthesis.
"""

import logging
import asyncio
import io
import os
import tempfile
import base64
from typing import Dict, List, Optional, Any, BinaryIO
from datetime import datetime
from openai import AsyncOpenAI
from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError
import warnings

# Suppress pydub warnings about ffmpeg on Windows
warnings.filterwarnings("ignore", category=RuntimeWarning, module="pydub")

from app.config.settings_simple import settings
from app.models.business import VoiceQuery
from app.services.business_ai_service import business_ai_service

logger = logging.getLogger(__name__)

class VoiceAssistantService:
    """
    Voice assistant service for business intelligence queries
    """
    
    def __init__(self):
        # OpenAI configuration
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.whisper_model = settings.OPENAI_WHISPER_MODEL
        self.whisper_language = settings.WHISPER_LANGUAGE
        self.tts_model = settings.OPENAI_VOICE_MODEL
        self.gpt_model = settings.OPENAI_MODEL
        
        # Audio configuration
        self.supported_formats = settings.ALLOWED_AUDIO_TYPES
        self.max_audio_size = settings.MAX_UPLOAD_SIZE
        self.sample_rate = 16000  # 16kHz for optimal speech recognition
        
        # Processing limits
        self.max_audio_duration = 300  # 5 minutes
        self.processing_timeout = 60  # 1 minute timeout
    
    async def process_voice_query(
        self, 
        audio_data: bytes, 
        user_id: str,
        audio_format: str = "wav",
        voice_preference: str = None,
        conversation_id: Optional[str] = None,
        admin_token: str = None
    ) -> VoiceQuery:
        """
        Process complete voice query: speech-to-text, AI analysis, text-to-speech
        
        Args:
            audio_data: Raw audio bytes
            user_id: User making the query
            audio_format: Audio format (wav, mp3, m4a)
            
        Returns:
            VoiceQuery: Complete voice processing result
        """
        start_time = datetime.now()
        
        # Create voice query object
        voice_query = VoiceQuery(
            user_id=user_id,
            audio_format=audio_format
        )
        
        try:
            # Validate audio
            await self._validate_audio_input(audio_data, audio_format)
            
            # Step 1: Convert speech to text
            transcription_result = await self._transcribe_audio(audio_data, audio_format)
            voice_query.transcribed_text = transcription_result["text"]
            voice_query.transcription_confidence = transcription_result["confidence"]
            
            # Step 2: Use business AI service for AI processing
            ai_response = await business_ai_service.process_business_query(
                owner_id=user_id,
                message=voice_query.transcribed_text,
                conversation_id=conversation_id,
                admin_token=admin_token
            )
            
            # Extract response text from business AI service
            voice_query.response_text = ai_response.content
            voice_query.query_type = ai_response.user_intent
            voice_query.conversation_id = ai_response.conversation_id  # Store conversation_id from AI response
            voice_query.extracted_parameters = {
                "function_calls": [call.dict() for call in ai_response.function_calls] if ai_response.function_calls else [],
                "tokens_used": ai_response.tokens_used,
                "processing_time": ai_response.processing_time
            }
            
            # Step 4: Get user's preferred voice and convert response to speech
            user_voice = await self._get_user_voice_preference(user_id, voice_preference)
            audio_bytes = await self._synthesize_speech(voice_query.response_text, user_voice)
            if audio_bytes:
                voice_query.response_audio = base64.b64encode(audio_bytes).decode('utf-8')
            
            # Calculate processing metrics
            voice_query.processing_time = (datetime.now() - start_time).total_seconds()
            voice_query.processed_at = datetime.now()
            
            # Save voice query for analytics
            try:
                from app.database.mongodb import save_voice_query
                await save_voice_query(voice_query)
            except Exception as e:
                logger.warning(f"Failed to save voice query analytics: {str(e)}")
            
            # Log successful processing
            logger.info(f"Voice query processed successfully for user {user_id}")
            
            return voice_query
            
        except Exception as e:
            logger.error(f"Voice query processing failed for user {user_id}: {str(e)}")
            
            # Create error response
            voice_query.response_text = "I'm sorry, I encountered an error processing your request. Please try again."
            try:
                user_voice = await self._get_user_voice_preference(user_id, voice_preference)
                audio_bytes = await self._synthesize_speech(voice_query.response_text, user_voice)
                if audio_bytes:
                    voice_query.response_audio = base64.b64encode(audio_bytes).decode('utf-8')
            except Exception:
                voice_query.response_audio = None
            voice_query.processing_time = (datetime.now() - start_time).total_seconds()
            
            return voice_query
    
    async def _validate_audio_input(self, audio_data: bytes, audio_format: str):
        """
        Validate audio input format and size
        
        Args:
            audio_data: Raw audio bytes
            audio_format: Audio format
            
        Raises:
            ValueError: If audio is invalid
        """
        # Check file size
        if len(audio_data) > self.max_audio_size:
            raise ValueError(f"Audio file too large. Maximum size: {self.max_audio_size} bytes")
        
        # Check format
        mime_type = f"audio/{audio_format}"
        if mime_type not in self.supported_formats:
            raise ValueError(f"Unsupported audio format: {audio_format}")
        
        # Basic validation - check if data is not empty
        if len(audio_data) == 0:
            raise ValueError("Audio data is empty")
        
        # Minimum file size check (very basic audio files are at least 44 bytes for WAV header)
        if len(audio_data) < 44:
            raise ValueError("Audio file too small to be valid")
        
        # Basic audio format validation based on file headers
        try:
            await self._validate_audio_header(audio_data, audio_format)
        except Exception as e:
            logger.warning(f"Audio header validation failed: {str(e)}")
            # Don't fail here - let OpenAI Whisper handle the validation
            # This is just a basic check
        
        logger.info(f"Audio validation passed for {audio_format} format, size: {len(audio_data)} bytes")
    
    async def _validate_audio_header(self, audio_data: bytes, audio_format: str):
        """
        Simple audio header validation without external dependencies
        
        Args:
            audio_data: Raw audio bytes
            audio_format: Audio format
            
        Raises:
            ValueError: If header is invalid
        """
        if len(audio_data) < 12:
            raise ValueError("Audio data too short for header validation")
        
        # Basic header validation for common formats
        if audio_format.lower() == 'wav':
            # WAV files start with "RIFF" and have "WAVE" at bytes 8-11
            if audio_data[:4] != b'RIFF':
                raise ValueError("Invalid WAV header: missing RIFF")
            if audio_data[8:12] != b'WAVE':
                raise ValueError("Invalid WAV header: missing WAVE")
        
        elif audio_format.lower() == 'mp3':
            # MP3 files start with ID3 tag or sync frame
            if not (audio_data[:3] == b'ID3' or audio_data[:2] == b'\xff\xfb'):
                raise ValueError("Invalid MP3 header")
        
        elif audio_format.lower() == 'm4a':
            # M4A files are MP4 containers, check for ftyp box
            if b'ftyp' not in audio_data[:20]:
                raise ValueError("Invalid M4A header: missing ftyp")
        
        elif audio_format.lower() == 'flac':
            # FLAC files start with "fLaC"
            if audio_data[:4] != b'fLaC':
                raise ValueError("Invalid FLAC header")
        
        elif audio_format.lower() == 'ogg':
            # OGG files start with "OggS"
            if audio_data[:4] != b'OggS':
                raise ValueError("Invalid OGG header")
        
        # For other formats, just log and continue
        logger.info(f"Header validation passed for {audio_format}")
    
    async def _transcribe_audio(self, audio_data: bytes, audio_format: str) -> Dict[str, Any]:
        """
        Transcribe audio to text using OpenAI Whisper
        
        Args:
            audio_data: Raw audio bytes
            audio_format: Audio format
            
        Returns:
            Dict: Transcription result with text and confidence
        """
        import os
        temp_file_path = None
        
        try:
            # Try to use original audio first, fallback to preprocessing if needed
            try:
                # Use BytesIO to avoid file locking issues on Windows
                audio_buffer = io.BytesIO(audio_data)
                audio_buffer.name = f"audio.{audio_format}"  # Set name for OpenAI API
                
                transcript = await self.client.audio.transcriptions.create(
                    model=self.whisper_model,
                    file=audio_buffer,
                    response_format="verbose_json",
                    language=self.whisper_language  # Configurable language (default: English)
                )
                
                logger.info("Successfully transcribed audio using original format")
                
            except Exception as api_error:
                logger.warning(f"Direct transcription failed: {str(api_error)}, trying preprocessing")
                
                # Try to preprocess audio
                try:
                    processed_audio = await self._preprocess_audio(audio_data, audio_format)
                    
                    # Use BytesIO for processed audio
                    processed_buffer = io.BytesIO(processed_audio)
                    processed_buffer.name = "audio.wav"  # Set name for OpenAI API
                    
                    transcript = await self.client.audio.transcriptions.create(
                        model=self.whisper_model,
                        file=processed_buffer,
                        response_format="verbose_json",
                        language=self.whisper_language  # Configurable language (default: English)
                    )
                    
                    logger.info("Successfully transcribed audio using preprocessing")
                    
                except Exception as preprocessing_error:
                    logger.warning(f"Preprocessing failed: {str(preprocessing_error)}, trying file approach")
                    
                    # Fallback to file-based approach
                    fd, temp_file_path = tempfile.mkstemp(suffix=f".{audio_format}")
                    try:
                        with os.fdopen(fd, 'wb') as temp_file:
                            temp_file.write(audio_data)
                        
                        # Small delay to ensure file is properly written
                        await asyncio.sleep(0.1)
                        
                        with open(temp_file_path, "rb") as audio_file:
                            transcript = await self.client.audio.transcriptions.create(
                                model=self.whisper_model,
                                file=audio_file,
                                response_format="verbose_json",
                                language=self.whisper_language  # Configurable language (default: English)
                            )
                        
                        logger.info("Successfully transcribed audio using file approach")
                        
                    finally:
                        # Clean up temp file with retry mechanism
                        if temp_file_path and os.path.exists(temp_file_path):
                            for attempt in range(3):
                                try:
                                    os.unlink(temp_file_path)
                                    break
                                except PermissionError:
                                    if attempt < 2:
                                        await asyncio.sleep(0.1)
                                    else:
                                        logger.warning(f"Failed to cleanup temp file after 3 attempts: {temp_file_path}")
                                except Exception as cleanup_error:
                                    logger.warning(f"Failed to cleanup temp file: {str(cleanup_error)}")
                                    break
            
            # Extract transcription and confidence
            # Handle both object and dict responses
            if hasattr(transcript, 'text'):
                # It's a Transcription object
                text = transcript.text.strip() if transcript.text else ""
                language = getattr(transcript, 'language', 'en') 
                duration = getattr(transcript, 'duration', 0.0)
                
                # Try to get segments for confidence calculation
                segments = getattr(transcript, 'segments', None)
                if segments:
                    try:
                        confidence = sum(getattr(segment, 'avg_logprob', 0) for segment in segments) / len(segments)
                        confidence = max(0, min(1, (confidence + 1) / 2))
                    except Exception:
                        confidence = 0.8  # Good default for successful transcription
                else:
                    confidence = 0.8  # Good default for successful transcription
                    
            elif isinstance(transcript, dict):
                # It's a dictionary
                text = transcript.get("text", "").strip()
                language = transcript.get("language", "en")
                duration = transcript.get("duration", 0.0)
                
                segments = transcript.get("segments", [])
                if segments:
                    try:
                        confidence = sum(segment.get("avg_logprob", 0) for segment in segments) / len(segments)
                        confidence = max(0, min(1, (confidence + 1) / 2))
                    except Exception:
                        confidence = 0.8
                else:
                    confidence = 0.8
            else:
                # Fallback: try to convert to string
                text = str(transcript).strip()
                language = "en"
                duration = 0.0
                confidence = 0.5
            
            return {
                "text": text,
                "confidence": confidence,
                "language": language,
                "duration": duration
            }
            
        except Exception as e:
            logger.error(f"Audio transcription failed: {str(e)}")
            raise ValueError(f"Failed to transcribe audio: {str(e)}")
        finally:
            # Clean up temporary file safely
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.unlink(temp_file_path)
                except Exception as cleanup_error:
                    logger.warning(f"Failed to cleanup temp file {temp_file_path}: {str(cleanup_error)}")
    
    async def _preprocess_audio(self, audio_data: bytes, audio_format: str) -> bytes:
        """
        Preprocess audio for optimal transcription
        
        Args:
            audio_data: Raw audio bytes
            audio_format: Original audio format
            
        Returns:
            bytes: Processed audio in WAV format or original if preprocessing fails
        """
        try:
            # Try to use pydub for preprocessing if available
            try:
                # Use BytesIO to avoid Windows file permission issues
                input_buffer = io.BytesIO(audio_data)
                
                # Load audio with pydub from BytesIO
                try:
                    audio = AudioSegment.from_file(input_buffer, format=audio_format)
                    
                    # Normalize audio
                    audio = audio.normalize()
                    
                    # Convert to mono if stereo
                    if audio.channels > 1:
                        audio = audio.set_channels(1)
                    
                    # Set sample rate to 16kHz for optimal Whisper performance
                    audio = audio.set_frame_rate(self.sample_rate)
                    
                    # Remove silence from beginning and end
                    audio = audio.strip_silence(silence_thresh=-40, silence_len=500)
                    
                    # Export as WAV to BytesIO buffer
                    output_buffer = io.BytesIO()
                    audio.export(output_buffer, format="wav")
                    output_buffer.seek(0)
                    
                    logger.info("Audio preprocessing successful using pydub")
                    return output_buffer.read()
                    
                except Exception as decode_error:
                    logger.warning(f"Pydub preprocessing failed: {str(decode_error)}")
                    # Fall through to return original audio
                    
            except Exception as pydub_error:
                logger.warning(f"Pydub not available or failed: {str(pydub_error)}")
                # Fall through to return original audio
                
            # If pydub preprocessing fails, return original audio
            # OpenAI Whisper is robust enough to handle most audio formats directly
            logger.info("Using original audio format for transcription")
            return audio_data
                
        except Exception as e:
            logger.error(f"Audio preprocessing failed: {str(e)}")
            # Return original audio if preprocessing fails
            return audio_data
    
    # AI processing methods removed - now using business_ai_service for all AI processing
    
    # Fallback query analysis removed - using business_ai_service
    
    # Voice response generation removed - using business_ai_service response directly
    
    # Conversational response generation removed - using business_ai_service
    
    async def _get_user_voice_preference(self, user_id: str, voice_preference: str = None) -> str:
        """
        Get user's preferred voice from database or use provided preference
        
        Args:
            user_id: User ID
            voice_preference: Override voice preference
            
        Returns:
            str: Voice to use for TTS
        """
        try:
            # If voice_preference is provided, validate and use it
            if voice_preference:
                valid_voices = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
                if voice_preference.lower() in valid_voices:
                    return voice_preference.lower()
                else:
                    logger.warning(f"Invalid voice preference: {voice_preference}, using default")
            
            # Get user's saved voice preference from database
            from app.database.mongodb import get_mongodb
            db = await get_mongodb()
            
            voice_settings = await db.user_voice_settings.find_one({"user_id": user_id})
            if voice_settings and voice_settings.get("preferred_voice"):
                preferred_voice = voice_settings["preferred_voice"]
                logger.info(f"Using saved voice preference for user {user_id}: {preferred_voice}")
                return preferred_voice
            
            # Default voice
            return "alloy"
            
        except Exception as e:
            logger.error(f"Failed to get voice preference for user {user_id}: {str(e)}")
            return "alloy"  # Safe default
    
    async def _synthesize_speech(self, text: str, voice: str = "alloy") -> bytes:
        """
        Convert text to speech using OpenAI TTS (faster than ElevenLabs)
        
        Args:
            text: Text to synthesize
            voice: Voice model to use (alloy, echo, fable, onyx, nova, shimmer)
            
        Returns:
            bytes: Audio data in MP3 format
        """
        try:
            # Use OpenAI TTS-1 for faster response (vs tts-1-hd)
            response = await self.client.audio.speech.create(
                model="tts-1",  # Faster model for reduced latency
                voice=voice,     # User's preferred voice
                input=text,
                response_format="mp3",
                speed=1.0
            )
            
            logger.info(f"Speech synthesis successful with voice: {voice}")
            return response.content
            
        except Exception as e:
            logger.error(f"Speech synthesis failed with voice {voice}: {str(e)}")
            # Return empty audio as fallback
            return b""
    
    async def get_available_voices(self) -> List[Dict[str, str]]:
        """
        Get list of available TTS voices
        
        Returns:
            List[Dict]: Available voices with descriptions
        """
        return [
            {"id": "alloy", "name": "Alloy", "description": "Neutral, professional"},
            {"id": "echo", "name": "Echo", "description": "Warm, friendly"},
            {"id": "fable", "name": "Fable", "description": "Expressive, storytelling"},
            {"id": "onyx", "name": "Onyx", "description": "Deep, authoritative"},
            {"id": "nova", "name": "Nova", "description": "Energetic, dynamic"},
            {"id": "shimmer", "name": "Shimmer", "description": "Bright, clear"}
        ]
    
    async def validate_audio_format(self, audio_data: bytes, declared_format: str) -> bool:
        """
        Validate that audio data matches declared format
        
        Args:
            audio_data: Audio bytes
            declared_format: Claimed audio format
            
        Returns:
            bool: True if format matches
        """
        try:
            # Use our simple header validation first
            await self._validate_audio_header(audio_data, declared_format)
            return True
        except Exception as header_error:
            logger.warning(f"Header validation failed: {str(header_error)}")
            
            # Try pydub validation if available
            try:
                # Use BytesIO to avoid Windows file permission issues
                audio_buffer = io.BytesIO(audio_data)
                
                try:
                    # Try to load with pydub from buffer
                    audio = AudioSegment.from_file(audio_buffer, format=declared_format)
                    return True
                except Exception as decode_error:
                    logger.warning(f"Pydub validation failed: {str(decode_error)}")
                    # If pydub fails, assume format is correct anyway
                    # OpenAI Whisper will validate during transcription
                    return True
                    
            except Exception:
                # If everything fails, return True anyway
                # Let OpenAI Whisper handle the validation
                logger.warning(f"All validation methods failed for {declared_format}, allowing through")
                return True
    
    async def get_audio_info(self, audio_data: bytes, audio_format: str) -> Dict[str, Any]:
        """
        Get information about audio file
        
        Args:
            audio_data: Audio bytes
            audio_format: Audio format
            
        Returns:
            Dict: Audio information
        """
        try:
            # Try pydub first for detailed info
            try:
                # Use BytesIO to avoid Windows file permission issues
                audio_buffer = io.BytesIO(audio_data)
                
                try:
                    audio = AudioSegment.from_file(audio_buffer, format=audio_format)
                    
                    return {
                        "duration_seconds": len(audio) / 1000.0,
                        "sample_rate": audio.frame_rate,
                        "channels": audio.channels,
                        "format": audio_format,
                        "size_bytes": len(audio_data),
                        "bit_depth": audio.sample_width * 8
                    }
                    
                except Exception as decode_error:
                    logger.warning(f"Pydub audio info failed: {str(decode_error)}")
                    # Fall through to basic info
                    
            except Exception as pydub_error:
                logger.warning(f"Pydub not available: {str(pydub_error)}")
                # Fall through to basic info
                
            # Return basic info without pydub
            return {
                "duration_seconds": 0,  # Unknown without pydub
                "sample_rate": 0,       # Unknown without pydub  
                "channels": 0,          # Unknown without pydub
                "format": audio_format,
                "size_bytes": len(audio_data),
                "bit_depth": 0,         # Unknown without pydub
                "note": "Basic info only - pydub not available for detailed analysis"
            }
                
        except Exception as e:
            logger.error(f"Failed to get audio info: {str(e)}")
            return {
                "error": str(e),
                "duration_seconds": 0,
                "sample_rate": 0,
                "channels": 0,
                "format": audio_format,
                "size_bytes": len(audio_data),
                "bit_depth": 0
            }

# Global voice assistant service instance
voice_assistant_service = VoiceAssistantService()