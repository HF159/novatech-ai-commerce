"""
Voice Call Integration Service

Comprehensive voice call processing with transcription, summarization,
and integration with the advanced memory system for business conversations.
"""

import json
import logging
import asyncio
import io
import tempfile
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, BinaryIO, Tuple
from dataclasses import dataclass
from enum import Enum
import openai
from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError

from app.config.settings import get_settings
from app.services.advanced_memory_service import AdvancedBusinessMemoryManager
from app.services.continuous_conversation_service import ContinuousConversationManager
from app.services.business_hours_service import BusinessHoursService, NotificationPriority, NotificationType
from app.services.laravel_function_calling import LaravelFunctionCalling

logger = logging.getLogger(__name__)
settings = get_settings()


class CallType(str, Enum):
    """Types of voice calls"""
    BUSINESS_QUERY = "business_query"
    CUSTOMER_SUPPORT = "customer_support"
    TEAM_MEETING = "team_meeting"
    VOICE_MEMO = "voice_memo"
    EMERGENCY = "emergency"
    GENERAL = "general"


class CallStatus(str, Enum):
    """Voice call processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    TRANSCRIBED = "transcribed"
    ANALYZED = "analyzed"
    SUMMARIZED = "summarized"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class VoiceCallSegment:
    """Individual segment of a voice call"""
    segment_id: str
    start_time: float
    end_time: float
    speaker: str  # "owner", "customer", "system", "unknown"
    transcript: str
    confidence: float
    sentiment: Optional[str] = None
    key_topics: List[str] = None


@dataclass
class VoiceCallAnalysis:
    """Analysis results from voice call processing"""
    call_duration: float
    participant_count: int
    owner_speaking_time: float
    customer_speaking_time: float
    silence_percentage: float
    overall_sentiment: str
    key_topics: List[str]
    action_items: List[str]
    business_insights: List[str]
    priority_level: NotificationPriority
    call_type: CallType
    summary: str
    detailed_summary: str


@dataclass
class VoiceCallRecord:
    """Complete voice call record"""
    call_id: str
    user_id: str
    call_type: CallType
    status: CallStatus
    created_at: datetime
    processed_at: Optional[datetime]
    audio_duration: float
    file_size: int
    segments: List[VoiceCallSegment]
    analysis: Optional[VoiceCallAnalysis]
    memory_integration: Dict[str, Any]
    follow_up_actions: List[Dict[str, Any]]


class VoiceCallService:
    """Service for comprehensive voice call processing and integration"""
    
    def __init__(self):
        self.memory_manager = AdvancedBusinessMemoryManager()
        self.conversation_manager = ContinuousConversationManager()
        self.business_hours_service = BusinessHoursService()
        self.laravel_functions = LaravelFunctionCalling()
        
        # OpenAI configuration
        self.openai_client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.whisper_model = "whisper-1"
        self.gpt_model = "gpt-4-turbo-preview"
        
        # Audio processing configuration
        self.supported_formats = ["wav", "mp3", "m4a", "ogg", "flac"]
        self.max_audio_size = 100 * 1024 * 1024  # 100MB
        self.max_duration = 3600  # 1 hour
        self.sample_rate = 16000
        
        # Analysis configuration
        self.min_segment_length = 2.0  # 2 seconds minimum
        self.silence_threshold = 0.1
        self.confidence_threshold = 0.7
    
    async def process_voice_call(
        self, 
        audio_data: bytes, 
        user_id: str,
        call_type: CallType = CallType.BUSINESS_QUERY,
        audio_format: str = "wav"
    ) -> VoiceCallRecord:
        """
        Process a complete voice call with transcription, analysis, and integration
        
        Args:
            audio_data: Raw audio data
            user_id: Business owner ID
            call_type: Type of voice call
            audio_format: Audio file format
            
        Returns:
            Complete voice call record with analysis
        """
        try:
            call_id = f"{user_id}_{datetime.now().timestamp()}"
            
            # Create initial call record
            call_record = VoiceCallRecord(
                call_id=call_id,
                user_id=user_id,
                call_type=call_type,
                status=CallStatus.PENDING,
                created_at=datetime.now(),
                processed_at=None,
                audio_duration=0.0,
                file_size=len(audio_data),
                segments=[],
                analysis=None,
                memory_integration={},
                follow_up_actions=[]
            )
            
            # Validate audio data
            validation_result = await self._validate_audio_data(audio_data, audio_format)
            if not validation_result["valid"]:
                call_record.status = CallStatus.FAILED
                return call_record
            
            call_record.audio_duration = validation_result["duration"]
            call_record.status = CallStatus.PROCESSING
            
            # Step 1: Transcribe audio
            logger.info(f"Transcribing voice call {call_id}")
            transcription_result = await self._transcribe_audio(audio_data, audio_format)
            
            if not transcription_result["success"]:
                call_record.status = CallStatus.FAILED
                return call_record
            
            call_record.segments = transcription_result["segments"]
            call_record.status = CallStatus.TRANSCRIBED
            
            # Step 2: Analyze call content
            logger.info(f"Analyzing voice call {call_id}")
            analysis_result = await self._analyze_call_content(call_record.segments, user_id)
            
            if not analysis_result["success"]:
                call_record.status = CallStatus.FAILED
                return call_record
            
            call_record.analysis = analysis_result["analysis"]
            call_record.status = CallStatus.ANALYZED
            
            # Step 3: Integrate with memory system
            logger.info(f"Integrating voice call {call_id} with memory system")
            memory_integration = await self._integrate_with_memory(call_record, user_id)
            call_record.memory_integration = memory_integration
            
            # Step 4: Generate follow-up actions
            logger.info(f"Generating follow-up actions for call {call_id}")
            follow_up_actions = await self._generate_follow_up_actions(call_record, user_id)
            call_record.follow_up_actions = follow_up_actions
            
            # Step 5: Create business alerts if needed
            await self._create_business_alerts(call_record, user_id)
            
            call_record.status = CallStatus.COMPLETED
            call_record.processed_at = datetime.now()
            
            # Store call record
            await self._store_call_record(call_record)
            
            logger.info(f"Voice call {call_id} processed successfully")
            return call_record
            
        except Exception as e:
            logger.error(f"Failed to process voice call: {str(e)}")
            call_record.status = CallStatus.FAILED
            return call_record
    
    async def _validate_audio_data(self, audio_data: bytes, audio_format: str) -> Dict[str, Any]:
        """Validate audio data format and size"""
        try:
            # Check file size
            if len(audio_data) > self.max_audio_size:
                return {
                    "valid": False,
                    "error": f"Audio file too large: {len(audio_data)} bytes (max: {self.max_audio_size})"
                }
            
            # Check format
            if audio_format.lower() not in self.supported_formats:
                return {
                    "valid": False,
                    "error": f"Unsupported audio format: {audio_format}"
                }
            
            # Try to load audio with pydub
            try:
                audio = AudioSegment.from_file(io.BytesIO(audio_data), format=audio_format)
                duration = len(audio) / 1000.0  # Convert to seconds
                
                if duration > self.max_duration:
                    return {
                        "valid": False,
                        "error": f"Audio too long: {duration}s (max: {self.max_duration}s)"
                    }
                
                return {
                    "valid": True,
                    "duration": duration,
                    "sample_rate": audio.frame_rate,
                    "channels": audio.channels
                }
                
            except CouldntDecodeError as e:
                return {
                    "valid": False,
                    "error": f"Could not decode audio: {str(e)}"
                }
            
        except Exception as e:
            return {
                "valid": False,
                "error": f"Audio validation failed: {str(e)}"
            }
    
    async def _transcribe_audio(self, audio_data: bytes, audio_format: str) -> Dict[str, Any]:
        """Transcribe audio using OpenAI Whisper"""
        try:
            # Create temporary file for OpenAI API
            with tempfile.NamedTemporaryFile(suffix=f".{audio_format}", delete=False) as temp_file:
                temp_file.write(audio_data)
                temp_file.flush()
                
                # Transcribe with OpenAI Whisper
                with open(temp_file.name, "rb") as audio_file:
                    transcript = await self.openai_client.audio.transcriptions.create(
                        model=self.whisper_model,
                        file=audio_file,
                        response_format="verbose_json",
                        timestamp_granularities=["segment"]
                    )
                
                # Process segments
                segments = []
                for i, segment in enumerate(transcript.segments):
                    segments.append(VoiceCallSegment(
                        segment_id=f"segment_{i}",
                        start_time=segment.start,
                        end_time=segment.end,
                        speaker="owner",  # Default to owner, can be enhanced with speaker diarization
                        transcript=segment.text.strip(),
                        confidence=getattr(segment, 'confidence', 0.9),
                        sentiment=None,
                        key_topics=[]
                    ))
                
                return {
                    "success": True,
                    "segments": segments,
                    "full_transcript": transcript.text,
                    "language": getattr(transcript, 'language', 'en')
                }
                
        except Exception as e:
            logger.error(f"Transcription failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _analyze_call_content(self, segments: List[VoiceCallSegment], user_id: str) -> Dict[str, Any]:
        """Analyze call content for insights, sentiment, and business intelligence"""
        try:
            # Combine all segments into full transcript
            full_transcript = " ".join([segment.transcript for segment in segments])
            
            # Calculate basic metrics
            total_duration = max([segment.end_time for segment in segments]) if segments else 0
            owner_speaking_time = sum([segment.end_time - segment.start_time for segment in segments if segment.speaker == "owner"])
            
            # Get user context for personalized analysis
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            # Analyze with OpenAI
            analysis_prompt = f"""
            Analyze this business voice call transcript and provide comprehensive insights:
            
            TRANSCRIPT:
            {full_transcript}
            
            USER CONTEXT:
            Business Settings: {json.dumps(context.business_settings.dict(), indent=2)}
            Owner Personality: {json.dumps(context.owner_personality.dict(), indent=2)}
            
            Provide detailed analysis in JSON format:
            {{
                "overall_sentiment": "positive|negative|neutral",
                "key_topics": ["topic1", "topic2", "topic3"],
                "action_items": ["action1", "action2", "action3"],
                "business_insights": ["insight1", "insight2", "insight3"],
                "priority_level": "low|medium|high|urgent|critical",
                "call_type": "business_query|customer_support|team_meeting|voice_memo|emergency|general",
                "summary": "Brief 1-2 sentence summary",
                "detailed_summary": "Detailed paragraph summary with key points and outcomes",
                "questions_asked": ["question1", "question2"],
                "decisions_made": ["decision1", "decision2"],
                "concerns_raised": ["concern1", "concern2"],
                "follow_up_needed": ["followup1", "followup2"]
            }}
            """
            
            response = await self.openai_client.chat.completions.create(
                model=self.gpt_model,
                messages=[{"role": "user", "content": analysis_prompt}],
                max_tokens=1500,
                temperature=0.3
            )
            
            analysis_data = json.loads(response.choices[0].message.content)
            
            # Create analysis object
            analysis = VoiceCallAnalysis(
                call_duration=total_duration,
                participant_count=len(set([segment.speaker for segment in segments])),
                owner_speaking_time=owner_speaking_time,
                customer_speaking_time=total_duration - owner_speaking_time,
                silence_percentage=0.0,  # Would need audio analysis for this
                overall_sentiment=analysis_data.get("overall_sentiment", "neutral"),
                key_topics=analysis_data.get("key_topics", []),
                action_items=analysis_data.get("action_items", []),
                business_insights=analysis_data.get("business_insights", []),
                priority_level=NotificationPriority(analysis_data.get("priority_level", "medium")),
                call_type=CallType(analysis_data.get("call_type", "general")),
                summary=analysis_data.get("summary", "Voice call processed"),
                detailed_summary=analysis_data.get("detailed_summary", "No detailed summary available")
            )
            
            return {
                "success": True,
                "analysis": analysis,
                "raw_analysis": analysis_data
            }
            
        except Exception as e:
            logger.error(f"Call analysis failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _integrate_with_memory(self, call_record: VoiceCallRecord, user_id: str) -> Dict[str, Any]:
        """Integrate voice call with advanced memory system"""
        try:
            # Create conversation messages from call segments
            call_messages = []
            for segment in call_record.segments:
                call_messages.append({
                    "content": segment.transcript,
                    "timestamp": (call_record.created_at + timedelta(seconds=segment.start_time)).isoformat(),
                    "role": "user" if segment.speaker == "owner" else "assistant",
                    "message_type": "voice_call",
                    "speaker": segment.speaker,
                    "confidence": segment.confidence
                })
            
            # Process through continuous conversation manager
            conversation_result = await self.conversation_manager.handle_voice_call(
                user_id=user_id,
                call_transcript=call_messages
            )
            
            # Update notes with call insights
            if call_record.analysis:
                notes_update = {
                    "timestamp": datetime.now().isoformat(),
                    "role": "system",
                    "content": f"Voice call processed: {call_record.analysis.summary}",
                    "intent": "voice_call_integration",
                    "call_id": call_record.call_id,
                    "call_type": call_record.call_type.value,
                    "key_topics": call_record.analysis.key_topics,
                    "action_items": call_record.analysis.action_items,
                    "business_insights": call_record.analysis.business_insights
                }
                
                await self.memory_manager.handle_message_interaction(user_id, notes_update)
            
            return {
                "conversation_processed": conversation_result.get("call_processed", False),
                "messages_count": len(call_messages),
                "memory_updated": True,
                "notes_updated": True
            }
            
        except Exception as e:
            logger.error(f"Memory integration failed: {str(e)}")
            return {
                "conversation_processed": False,
                "error": str(e)
            }
    
    async def _generate_follow_up_actions(self, call_record: VoiceCallRecord, user_id: str) -> List[Dict[str, Any]]:
        """Generate follow-up actions based on call analysis"""
        try:
            follow_up_actions = []
            
            if not call_record.analysis:
                return follow_up_actions
            
            # Create actions based on action items
            for action_item in call_record.analysis.action_items:
                action = {
                    "type": "action_item",
                    "description": action_item,
                    "priority": call_record.analysis.priority_level.value,
                    "due_date": (datetime.now() + timedelta(days=7)).isoformat(),
                    "created_from": "voice_call_analysis"
                }
                follow_up_actions.append(action)
            
            # Create notifications for high priority items
            if call_record.analysis.priority_level in [NotificationPriority.HIGH, NotificationPriority.URGENT, NotificationPriority.CRITICAL]:
                notification_action = {
                    "type": "notification",
                    "description": f"Follow up on high priority voice call: {call_record.analysis.summary}",
                    "priority": call_record.analysis.priority_level.value,
                    "scheduled_for": (datetime.now() + timedelta(hours=24)).isoformat(),
                    "created_from": "voice_call_priority"
                }
                follow_up_actions.append(notification_action)
            
            # Create business alerts if needed
            if call_record.analysis.business_insights:
                for insight in call_record.analysis.business_insights:
                    alert_action = {
                        "type": "business_alert",
                        "description": f"Business insight from voice call: {insight}",
                        "priority": "medium",
                        "action_required": True,
                        "created_from": "voice_call_insights"
                    }
                    follow_up_actions.append(alert_action)
            
            return follow_up_actions
            
        except Exception as e:
            logger.error(f"Failed to generate follow-up actions: {str(e)}")
            return []
    
    async def _create_business_alerts(self, call_record: VoiceCallRecord, user_id: str):
        """Create business alerts based on call analysis"""
        try:
            if not call_record.analysis:
                return
            
            # Create alert for urgent calls
            if call_record.analysis.priority_level == NotificationPriority.URGENT:
                await self.business_hours_service.create_business_alert(
                    user_id=user_id,
                    alert_type=NotificationType.SYSTEM_ALERT,
                    priority=NotificationPriority.URGENT,
                    title="Urgent Voice Call Processed",
                    message=f"Urgent voice call processed: {call_record.analysis.summary}",
                    data={
                        "call_id": call_record.call_id,
                        "call_type": call_record.call_type.value,
                        "key_topics": call_record.analysis.key_topics,
                        "action_items": call_record.analysis.action_items
                    }
                )
            
            # Create alert for negative sentiment
            if call_record.analysis.overall_sentiment == "negative":
                await self.business_hours_service.create_business_alert(
                    user_id=user_id,
                    alert_type=NotificationType.CUSTOMER_ALERT,
                    priority=NotificationPriority.HIGH,
                    title="Negative Sentiment Detected in Voice Call",
                    message=f"Voice call with negative sentiment detected: {call_record.analysis.summary}",
                    data={
                        "call_id": call_record.call_id,
                        "sentiment": call_record.analysis.overall_sentiment,
                        "detailed_summary": call_record.analysis.detailed_summary
                    }
                )
            
        except Exception as e:
            logger.error(f"Failed to create business alerts: {str(e)}")
    
    async def _store_call_record(self, call_record: VoiceCallRecord):
        """Store call record in database"""
        try:
            # Store in MongoDB (would need to implement proper storage)
            call_data = {
                "call_id": call_record.call_id,
                "user_id": call_record.user_id,
                "call_type": call_record.call_type.value,
                "status": call_record.status.value,
                "created_at": call_record.created_at.isoformat(),
                "processed_at": call_record.processed_at.isoformat() if call_record.processed_at else None,
                "audio_duration": call_record.audio_duration,
                "file_size": call_record.file_size,
                "segments_count": len(call_record.segments),
                "analysis": call_record.analysis.__dict__ if call_record.analysis else None,
                "memory_integration": call_record.memory_integration,
                "follow_up_actions": call_record.follow_up_actions
            }
            
            # Store through memory manager
            await self.memory_manager.handle_message_interaction(
                call_record.user_id,
                {
                    "timestamp": datetime.now().isoformat(),
                    "role": "system",
                    "content": f"Voice call record stored: {call_record.call_id}",
                    "intent": "voice_call_storage",
                    "call_record": call_data
                }
            )
            
        except Exception as e:
            logger.error(f"Failed to store call record: {str(e)}")
    
    async def get_call_history(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get voice call history for user"""
        try:
            # Get call history from memory system
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            call_history = []
            for message in context.short_memory.current_conversation[-50:]:  # Check last 50 messages
                if hasattr(message, 'intent') and message.intent == "voice_call_storage":
                    call_record = getattr(message, 'call_record', {})
                    if call_record:
                        call_history.append(call_record)
            
            # Sort by created_at and limit
            call_history.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            return call_history[:limit]
            
        except Exception as e:
            logger.error(f"Failed to get call history: {str(e)}")
            return []
    
    async def get_call_analytics(self, user_id: str, days: int = 30) -> Dict[str, Any]:
        """Get voice call analytics for user"""
        try:
            call_history = await self.get_call_history(user_id, limit=100)
            
            # Filter by date range
            cutoff_date = datetime.now() - timedelta(days=days)
            recent_calls = [
                call for call in call_history 
                if datetime.fromisoformat(call.get('created_at', '')) > cutoff_date
            ]
            
            if not recent_calls:
                return {
                    "total_calls": 0,
                    "total_duration": 0,
                    "average_duration": 0,
                    "sentiment_distribution": {},
                    "call_types": {},
                    "priority_distribution": {}
                }
            
            # Calculate analytics
            total_calls = len(recent_calls)
            total_duration = sum([call.get('audio_duration', 0) for call in recent_calls])
            average_duration = total_duration / total_calls if total_calls > 0 else 0
            
            # Sentiment distribution
            sentiment_counts = {}
            call_type_counts = {}
            priority_counts = {}
            
            for call in recent_calls:
                analysis = call.get('analysis', {})
                if analysis:
                    sentiment = analysis.get('overall_sentiment', 'neutral')
                    sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
                    
                    call_type = call.get('call_type', 'general')
                    call_type_counts[call_type] = call_type_counts.get(call_type, 0) + 1
                    
                    priority = analysis.get('priority_level', 'medium')
                    priority_counts[priority] = priority_counts.get(priority, 0) + 1
            
            return {
                "total_calls": total_calls,
                "total_duration": round(total_duration, 2),
                "average_duration": round(average_duration, 2),
                "sentiment_distribution": sentiment_counts,
                "call_types": call_type_counts,
                "priority_distribution": priority_counts,
                "analysis_period_days": days
            }
            
        except Exception as e:
            logger.error(f"Failed to get call analytics: {str(e)}")
            return {"error": str(e)}
    
    async def summarize_call_transcript(self, call_id: str, user_id: str) -> Dict[str, Any]:
        """Generate a comprehensive summary of a specific call"""
        try:
            call_history = await self.get_call_history(user_id, limit=100)
            
            # Find the specific call
            target_call = None
            for call in call_history:
                if call.get('call_id') == call_id:
                    target_call = call
                    break
            
            if not target_call:
                return {
                    "success": False,
                    "error": "Call not found"
                }
            
            analysis = target_call.get('analysis', {})
            
            return {
                "success": True,
                "call_id": call_id,
                "summary": analysis.get('summary', 'No summary available'),
                "detailed_summary": analysis.get('detailed_summary', 'No detailed summary available'),
                "key_topics": analysis.get('key_topics', []),
                "action_items": analysis.get('action_items', []),
                "business_insights": analysis.get('business_insights', []),
                "sentiment": analysis.get('overall_sentiment', 'neutral'),
                "priority": analysis.get('priority_level', 'medium'),
                "call_type": target_call.get('call_type', 'general'),
                "duration": target_call.get('audio_duration', 0),
                "processed_at": target_call.get('processed_at')
            }
            
        except Exception as e:
            logger.error(f"Failed to summarize call transcript: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }