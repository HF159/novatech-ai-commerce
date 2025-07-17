"""
ElevenLabs Voice Service

Handles text-to-speech conversion using ElevenLabs API.
Provides fallback functionality when API key is not available.
"""

import logging
import asyncio
import httpx
import base64
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta

from app.config.settings_simple import settings

logger = logging.getLogger(__name__)


class ElevenLabsServiceError(Exception):
    """Custom ElevenLabs service error"""
    pass


class ElevenLabsQuotaError(ElevenLabsServiceError):
    """ElevenLabs quota exceeded"""
    pass


class ElevenLabsService:
    """
    ElevenLabs text-to-speech service
    """
    
    def __init__(self):
        self.api_key = settings.ELEVENLABS_API_KEY
        self.default_voice_id = settings.ELEVENLABS_DEFAULT_VOICE_ID
        self.base_url = "https://api.elevenlabs.io/v1"
        self.quota_characters = settings.VOICE_QUOTA_FREE_CHARACTERS
        self.quota_minutes = settings.VOICE_QUOTA_FREE_MINUTES
        
        # Usage tracking (in production, this should be in database)
        self.usage_tracking = {
            "characters_used": 0,
            "minutes_used": 0.0,
            "last_reset": datetime.now()
        }
    
    async def text_to_speech_single(
        self,
        text: str,
        voice_id: Optional[str] = None,
        model_id: str = "eleven_monolingual_v1",
        voice_settings: Optional[Dict[str, Any]] = None
    ) -> Optional[str]:
        """
        Convert single text to speech using ElevenLabs API
        
        Args:
            text: Text to convert to speech
            voice_id: Voice ID to use (defaults to configured default)
            model_id: ElevenLabs model ID
            voice_settings: Voice settings (stability, similarity_boost)
            
        Returns:
            Base64 encoded audio data or None if failed
        """
        try:
            # Check if API key is available
            if not self.api_key:
                logger.warning("ElevenLabs API key not configured - returning None for voice")
                return None
            
            # Use default voice if not specified
            if not voice_id:
                voice_id = self.default_voice_id
            
            # Check quota
            if not self._check_quota(text):
                logger.warning("ElevenLabs quota exceeded - returning None for voice")
                return None
            
            # Default voice settings
            if not voice_settings:
                voice_settings = {
                    "stability": 0.5,
                    "similarity_boost": 0.75
                }
            
            # Prepare request
            url = f"{self.base_url}/text-to-speech/{voice_id}"
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.api_key
            }
            
            data = {
                "text": text,
                "model_id": model_id,
                "voice_settings": voice_settings
            }
            
            # Make API request
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=data, headers=headers)
                
                if response.status_code == 200:
                    audio_content = response.content
                    
                    # Track usage
                    self._track_usage(text, len(audio_content))
                    
                    # Return base64 encoded audio
                    return base64.b64encode(audio_content).decode('utf-8')
                
                elif response.status_code == 401:
                    logger.error("ElevenLabs API authentication failed")
                    return None
                
                elif response.status_code == 429:
                    logger.error("ElevenLabs rate limit exceeded")
                    raise ElevenLabsQuotaError("Rate limit exceeded")
                
                else:
                    error_text = response.text
                    logger.error(f"ElevenLabs API error {response.status_code}: {error_text}")
                    return None
        
        except httpx.RequestError as e:
            logger.error(f"Network error calling ElevenLabs API: {str(e)}")
            return None
        
        except Exception as e:
            logger.error(f"Unexpected error in ElevenLabs TTS: {str(e)}")
            return None
    
    async def text_to_speech_batch(
        self,
        texts: List[str],
        voice_id: Optional[str] = None,
        model_id: str = "eleven_monolingual_v1"
    ) -> List[Optional[str]]:
        """
        Convert multiple texts to speech
        
        Args:
            texts: List of texts to convert
            voice_id: Voice ID to use
            model_id: ElevenLabs model ID
            
        Returns:
            List of base64 encoded audio data (None for failures)
        """
        tasks = []
        for text in texts:
            task = self.text_to_speech_single(text, voice_id, model_id)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Convert exceptions to None
        processed_results = []
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"Batch TTS error: {str(result)}")
                processed_results.append(None)
            else:
                processed_results.append(result)
        
        return processed_results
    
    async def get_available_voices(self) -> List[Dict[str, Any]]:
        """
        Get list of available voices from ElevenLabs
        
        Returns:
            List of voice information dictionaries
        """
        try:
            if not self.api_key:
                return []
            
            url = f"{self.base_url}/voices"
            headers = {"xi-api-key": self.api_key}
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=headers)
                if response.status_code == 200:
                    data = response.json()
                    return data.get("voices", [])
                else:
                    logger.error(f"Failed to fetch voices: {response.status_code}")
                    return []
        
        except Exception as e:
            logger.error(f"Error fetching ElevenLabs voices: {str(e)}")
            return []
    
    async def get_voice_settings(self, voice_id: str) -> Optional[Dict[str, Any]]:
        """
        Get voice settings for a specific voice
        
        Args:
            voice_id: Voice ID to get settings for
            
        Returns:
            Voice settings dictionary or None
        """
        try:
            if not self.api_key:
                return None
            
            url = f"{self.base_url}/voices/{voice_id}/settings"
            headers = {"xi-api-key": self.api_key}
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=headers)
                if response.status_code == 200:
                    return response.json()
                else:
                    logger.error(f"Failed to fetch voice settings: {response.status_code}")
                    return None
        
        except Exception as e:
            logger.error(f"Error fetching voice settings: {str(e)}")
            return None
    
    def _check_quota(self, text: str) -> bool:
        """
        Check if we have quota remaining for the text
        
        Args:
            text: Text to check quota for
            
        Returns:
            True if quota available, False otherwise
        """
        # Reset tracking if it's a new month (simple implementation)
        now = datetime.now()
        if (now - self.usage_tracking["last_reset"]).days >= 30:
            self.usage_tracking = {
                "characters_used": 0,
                "minutes_used": 0.0,
                "last_reset": now
            }
        
        # Check character quota
        text_length = len(text)
        if (self.usage_tracking["characters_used"] + text_length) > self.quota_characters:
            return False
        
        # For simplicity, assume 1 character = 0.1 seconds of audio
        estimated_minutes = (text_length * 0.1) / 60
        if (self.usage_tracking["minutes_used"] + estimated_minutes) > self.quota_minutes:
            return False
        
        return True
    
    def _track_usage(self, text: str, audio_size: int):
        """
        Track usage for quota management
        
        Args:
            text: Original text
            audio_size: Size of generated audio in bytes
        """
        # Track character usage
        self.usage_tracking["characters_used"] += len(text)
        
        # Estimate audio duration (rough approximation)
        estimated_duration_seconds = len(text) * 0.1
        estimated_duration_minutes = estimated_duration_seconds / 60
        self.usage_tracking["minutes_used"] += estimated_duration_minutes
        
        logger.debug(f"ElevenLabs usage: {self.usage_tracking['characters_used']}/{self.quota_characters} chars, "
                    f"{self.usage_tracking['minutes_used']:.2f}/{self.quota_minutes} minutes")
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """
        Get current usage statistics
        
        Returns:
            Usage statistics dictionary
        """
        return {
            "characters_used": self.usage_tracking["characters_used"],
            "characters_quota": self.quota_characters,
            "characters_remaining": self.quota_characters - self.usage_tracking["characters_used"],
            "minutes_used": round(self.usage_tracking["minutes_used"], 2),
            "minutes_quota": self.quota_minutes,
            "minutes_remaining": round(self.quota_minutes - self.usage_tracking["minutes_used"], 2),
            "last_reset": self.usage_tracking["last_reset"].isoformat(),
            "api_key_configured": bool(self.api_key)
        }


# Create service instance
elevenlabs_service = ElevenLabsService()