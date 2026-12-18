"""
Voice Service - ElevenLabs Integration

Handles voice-to-voice functionality for business AI with usage tracking and limits.
"""

import httpx
import asyncio
import logging
import io
import base64
from typing import Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from pydantic import BaseModel

from app.config.settings_simple import settings
from app.database.mongodb import get_mongodb

logger = logging.getLogger(__name__)

class VoiceUsage(BaseModel):
    """Voice usage tracking model"""
    user_id: str
    characters_used: int
    minutes_used: float
    requests_count: int
    last_reset: datetime
    monthly_limit_characters: int = 10000  # Free tier limit
    monthly_limit_minutes: float = 10.0    # Approximately 10 minutes

class VoiceQuota(BaseModel):
    """Voice quota information"""
    characters_remaining: int
    minutes_remaining: float
    characters_used: int
    minutes_used: float
    quota_reset_date: datetime
    subscription_tier: str = "free"  # free, starter, creator, pro
    is_quota_exceeded: bool = False

class ElevenLabsService:
    """
    ElevenLabs API integration for text-to-speech and voice cloning
    """
    
    def __init__(self):
        # ElevenLabs API configuration
        self.api_key = settings.ELEVENLABS_API_KEY if hasattr(settings, 'ELEVENLABS_API_KEY') else None
        self.base_url = "https://api.elevenlabs.io/v1"
        self.default_voice_id = "21m00Tcm4TlvDq8ikWAM"  # Rachel voice
        
        # Voice settings
        self.voice_settings = {
            "stability": 0.75,
            "similarity_boost": 0.75,
            "style": 0.0,
            "use_speaker_boost": True
        }
        
        # Usage limits for different tiers
        self.tier_limits = {
            "free": {"characters": 10000, "minutes": 10.0},
            "starter": {"characters": 30000, "minutes": 30.0},
            "creator": {"characters": 100000, "minutes": 100.0},
            "pro": {"characters": 500000, "minutes": 500.0}
        }
        
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def text_to_speech(
        self, 
        text: str, 
        user_id: str,
        voice_id: Optional[str] = None,
        voice_settings: Optional[Dict] = None
    ) -> Tuple[Optional[bytes], VoiceQuota, Optional[str]]:
        """
        Convert text to speech using ElevenLabs API
        
        Args:
            text: Text to convert to speech
            user_id: User identifier for quota tracking
            voice_id: ElevenLabs voice ID (optional)
            voice_settings: Voice configuration (optional)
            
        Returns:
            Tuple[audio_bytes, voice_quota, error_message]
        """
        try:
            # Check quota before processing
            quota = await self.get_user_quota(user_id)
            if quota.is_quota_exceeded:
                return None, quota, "Voice quota exceeded. Please upgrade your plan."
            
            # Estimate character usage
            character_count = len(text)
            estimated_minutes = character_count / 1000 * 1.0  # Rough estimation
            
            if character_count > quota.characters_remaining:
                quota.is_quota_exceeded = True
                return None, quota, f"Not enough characters remaining. Need {character_count}, have {quota.characters_remaining}."
            
            if not self.api_key:
                # Production mode - require valid API key
                logger.error("ElevenLabs API key not configured")
                return None, quota, "ElevenLabs API key not configured. Voice synthesis unavailable."
            
            # Prepare request
            voice_id = voice_id or self.default_voice_id
            settings_to_use = voice_settings or self.voice_settings
            
            url = f"{self.base_url}/text-to-speech/{voice_id}"
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.api_key
            }
            
            payload = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": settings_to_use
            }
            
            # Make API request
            response = await self.client.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                audio_data = response.content
                
                # Track actual usage
                await self.track_usage(user_id, character_count, estimated_minutes)
                updated_quota = await self.get_user_quota(user_id)
                
                logger.info(f"TTS successful: {character_count} characters, user {user_id}")
                return audio_data, updated_quota, None
            
            elif response.status_code == 401:
                return None, quota, "Invalid ElevenLabs API key"
            
            elif response.status_code == 429:
                return None, quota, "ElevenLabs rate limit exceeded. Please try again later."
            
            else:
                error_msg = f"ElevenLabs API error: {response.status_code}"
                logger.error(f"{error_msg} - {response.text}")
                return None, quota, error_msg
                
        except Exception as e:
            logger.error(f"TTS error: {str(e)}")
            return None, quota, f"Voice synthesis error: {str(e)}"
    
    async def get_available_voices(self) -> Dict[str, Any]:
        """
        Get available voices from ElevenLabs
        
        Returns:
            Dict with voice information
        """
        try:
            if not self.api_key:
                # Return default voices for testing
                return {
                    "voices": [
                        {
                            "voice_id": "21m00Tcm4TlvDq8ikWAM",
                            "name": "Rachel",
                            "category": "premade",
                            "description": "Young American Female"
                        },
                        {
                            "voice_id": "AZnzlk1XvdvUeBnXmlld",
                            "name": "Domi",
                            "category": "premade", 
                            "description": "Young American Female"
                        }
                    ]
                }
            
            url = f"{self.base_url}/voices"
            headers = {"xi-api-key": self.api_key}
            
            response = await self.client.get(url, headers=headers)
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to get voices: {response.status_code}")
                return {"voices": []}
                
        except Exception as e:
            logger.error(f"Error getting voices: {str(e)}")
            return {"voices": []}
    
    async def get_user_quota(self, user_id: str) -> VoiceQuota:
        """
        Get user's current voice usage quota
        
        Args:
            user_id: User identifier
            
        Returns:
            VoiceQuota: Current quota information
        """
        try:
            mongodb = await get_mongodb()
            
            # Get current month's usage
            current_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            
            usage_doc = await mongodb.voice_usage.find_one({
                "user_id": user_id,
                "month": current_month
            })
            
            if not usage_doc:
                # Initialize usage for new user/month
                usage_doc = {
                    "user_id": user_id,
                    "month": current_month,
                    "characters_used": 0,
                    "minutes_used": 0.0,
                    "requests_count": 0,
                    "subscription_tier": "free"
                }
                await mongodb.voice_usage.insert_one(usage_doc)
            
            # Get tier limits
            tier = usage_doc.get("subscription_tier", "free")
            limits = self.tier_limits.get(tier, self.tier_limits["free"])
            
            # Calculate remaining quota
            characters_used = usage_doc.get("characters_used", 0)
            minutes_used = usage_doc.get("minutes_used", 0.0)
            
            characters_remaining = max(0, limits["characters"] - characters_used)
            minutes_remaining = max(0.0, limits["minutes"] - minutes_used)
            
            # Check if quota exceeded
            is_quota_exceeded = (characters_remaining <= 0 or minutes_remaining <= 0.1)
            
            # Next reset date (first day of next month)
            next_month = current_month + timedelta(days=32)
            quota_reset_date = next_month.replace(day=1)
            
            return VoiceQuota(
                characters_remaining=characters_remaining,
                minutes_remaining=round(minutes_remaining, 2),
                characters_used=characters_used,
                minutes_used=round(minutes_used, 2),
                quota_reset_date=quota_reset_date,
                subscription_tier=tier,
                is_quota_exceeded=is_quota_exceeded
            )
            
        except Exception as e:
            logger.error(f"Error getting user quota: {str(e)}")
            # Return default quota on error
            return VoiceQuota(
                characters_remaining=10000,
                minutes_remaining=10.0,
                characters_used=0,
                minutes_used=0.0,
                quota_reset_date=datetime.now() + timedelta(days=30),
                subscription_tier="free",
                is_quota_exceeded=False
            )
    
    async def track_usage(self, user_id: str, characters: int, minutes: float):
        """
        Track voice usage for quota management
        
        Args:
            user_id: User identifier
            characters: Number of characters processed
            minutes: Estimated minutes of audio generated
        """
        try:
            mongodb = await get_mongodb()
            current_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            
            # Update usage
            await mongodb.voice_usage.update_one(
                {
                    "user_id": user_id,
                    "month": current_month
                },
                {
                    "$inc": {
                        "characters_used": characters,
                        "minutes_used": minutes,
                        "requests_count": 1
                    },
                    "$set": {
                        "last_request": datetime.now()
                    }
                },
                upsert=True
            )
            
            logger.info(f"Usage tracked: {characters} chars, {minutes:.2f} min for user {user_id}")
            
        except Exception as e:
            logger.error(f"Error tracking usage: {str(e)}")
    
    async def upgrade_user_subscription(self, user_id: str, tier: str) -> bool:
        """
        Upgrade user's subscription tier (called from website)
        
        Args:
            user_id: User identifier
            tier: New subscription tier (starter, creator, pro)
            
        Returns:
            bool: Success status
        """
        try:
            mongodb = await get_mongodb()
            current_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            
            if tier not in self.tier_limits:
                return False
            
            # Update subscription tier
            await mongodb.voice_usage.update_one(
                {
                    "user_id": user_id,
                    "month": current_month
                },
                {
                    "$set": {
                        "subscription_tier": tier,
                        "upgraded_at": datetime.now()
                    }
                },
                upsert=True
            )
            
            logger.info(f"User {user_id} upgraded to {tier} tier")
            return True
            
        except Exception as e:
            logger.error(f"Error upgrading subscription: {str(e)}")
            return False
    
    async def get_voice_settings_for_business_ai(self) -> Dict[str, Any]:
        """
        Get optimized voice settings for business AI responses
        
        Returns:
            Dict: Voice settings optimized for business/professional tone
        """
        return {
            "stability": 0.85,      # More stable for professional tone
            "similarity_boost": 0.80,  # Clear similarity to selected voice
            "style": 0.2,           # Slight style variation for natural speech
            "use_speaker_boost": True
        }
    
    async def cleanup(self):
        """Clean up HTTP client"""
        await self.client.aclose()

# Global voice service instance
voice_service = ElevenLabsService()

class VoiceBusinessAI:
    """
    Voice-enabled Business AI service combining text analysis with voice synthesis
    """
    
    def __init__(self):
        self.voice_service = voice_service
    
    async def process_voice_query(
        self,
        user_id: str,
        text_query: str,
        voice_enabled: bool = False,
        voice_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process business query and optionally return voice response
        
        Args:
            user_id: Business owner user ID
            text_query: Business query text
            voice_enabled: Whether to generate voice response
            voice_id: Preferred voice ID
            
        Returns:
            Dict with text response and optional voice data
        """
        try:
            # Import here to avoid circular imports
            from app.services.business_ai_service import business_ai_service
            
            # Process business query with text AI
            ai_response = await business_ai_service.process_business_query(
                owner_id=user_id,
                message=text_query
            )
            
            # Get quota info and ensure it's serializable
            quota_info = await self.voice_service.get_user_quota(user_id)
            quota_dict = quota_info.dict() if hasattr(quota_info, 'dict') else {}
            
            result = {
                "text_response": str(ai_response.content) if ai_response.content else "",
                "processing_time": float(ai_response.processing_time) if ai_response.processing_time else 0.0,
                "user_intent": str(ai_response.user_intent) if ai_response.user_intent else "",
                "function_calls": [str(call) for call in (ai_response.function_calls if hasattr(ai_response, 'function_calls') else [])],
                "voice_enabled": bool(voice_enabled),
                "quota_info": quota_dict
            }
            
            # Generate voice response if requested
            if voice_enabled and ai_response.content:
                voice_settings = await self.voice_service.get_voice_settings_for_business_ai()
                
                audio_data, updated_quota, error = await self.voice_service.text_to_speech(
                    text=ai_response.content,
                    user_id=user_id,
                    voice_id=voice_id,
                    voice_settings=voice_settings
                )
                
                if audio_data:
                    # Encode audio as base64 for JSON response
                    result["voice_response"] = {
                        "audio_data": base64.b64encode(audio_data).decode('utf-8'),
                        "audio_format": "mp3",
                        "character_count": len(ai_response.content)
                    }
                    result["quota_info"] = updated_quota.dict() if hasattr(updated_quota, 'dict') else updated_quota
                else:
                    result["voice_error"] = str(error) if error else ""
                    result["quota_info"] = updated_quota.dict() if hasattr(updated_quota, 'dict') else updated_quota
            
            return result
            
        except Exception as e:
            logger.error(f"Voice business AI error: {str(e)}")
            # Get quota safely in error case
            try:
                error_quota = await self.voice_service.get_user_quota(user_id)
                error_quota_dict = error_quota.dict() if hasattr(error_quota, 'dict') else {}
            except Exception:
                error_quota_dict = {}
            
            return {
                "text_response": "I apologize, but I'm having technical difficulties processing your business query right now.",
                "voice_enabled": False,
                "error": str(e),
                "quota_info": error_quota_dict
            }

# Global voice business AI instance
voice_business_ai = VoiceBusinessAI()