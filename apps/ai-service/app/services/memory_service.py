"""
AI Memory Management Service

Manages the 3-layer memory system:
1. Short-term memory (session context)
2. Long-term memory (conversation summaries)
3. User personality memory (deep personalization)
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any, Tuple
from openai import AsyncOpenAI

from app.config.settings_simple import settings
from app.config.database import get_mongodb
from app.models.memory import (
    ShortTermMemory, LongTermMemory, PersonalityMemory, ConversationSummary,
    MemoryContext, MemoryUpdate, MemoryType, CommunicationStyle, 
    ShoppingPersona, DecisionMakingStyle, ResponseLength
)
from app.models.conversation import ChatMessage, MessageRole, SentimentType
from app.models.user import UserProfile

logger = logging.getLogger(__name__)


class MemoryAnalysisError(Exception):
    """Custom memory analysis error"""
    pass


class MemoryService:
    """
    Comprehensive memory management service for AI personalization
    """
    
    def __init__(self):
        self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
        
        # Memory configuration
        self.short_term_limit = 20  # Max messages in short-term memory
        self.session_timeout_minutes = 30
        self.personality_update_threshold = 5  # Messages before personality update
        
        # In-memory cache for active sessions
        self.active_sessions: Dict[str, ShortTermMemory] = {}
        
    # ========================================
    # Short-Term Memory Management
    # ========================================
    
    async def get_short_term_memory(self, user_id: str, session_id: Optional[str] = None) -> ShortTermMemory:
        """
        Get or create short-term memory for user session
        """
        try:
            # Check in-memory cache first
            cache_key = f"{user_id}_{session_id}" if session_id else user_id
            
            logger.debug(f"Looking for memory with cache_key: {cache_key}")
            logger.debug(f"Active sessions: {list(self.active_sessions.keys())}")
            
            if cache_key in self.active_sessions:
                memory = self.active_sessions[cache_key]
                logger.debug(f"Found cached memory with {len(memory.messages)} messages")
                if not memory.is_expired(self.session_timeout_minutes):
                    return memory
                else:
                    # Session expired, clean up
                    logger.info(f"Session expired for {cache_key}, cleaning up")
                    del self.active_sessions[cache_key]
            
            # Try to load from database
            db = await get_mongodb()
            memory_data = await db.short_term_memory.find_one({
                "user_id": user_id,
                "session_id": session_id
            })
            
            if memory_data:
                memory = ShortTermMemory(**memory_data)
                if not memory.is_expired(self.session_timeout_minutes):
                    self.active_sessions[cache_key] = memory
                    return memory
            
            # Create new short-term memory
            memory = ShortTermMemory(
                user_id=user_id,
                session_id=session_id or f"session_{user_id}_{int(datetime.now().timestamp())}"
            )
            
            self.active_sessions[cache_key] = memory
            await self._save_short_term_memory(memory)
            
            logger.info(f"Created new short-term memory for user {user_id}")
            return memory
            
        except Exception as e:
            logger.error(f"Failed to get short-term memory for {user_id}: {str(e)}")
            # Return empty memory as fallback
            return ShortTermMemory(user_id=user_id)
    
    async def add_message_to_memory(self, user_id: str, message: ChatMessage, session_id: Optional[str] = None):
        """
        Add message to short-term memory with automatic management
        """
        try:
            memory = await self.get_short_term_memory(user_id, session_id)
            logger.info(f"Adding message to memory for user {user_id}, session {session_id}")
            logger.info(f"Message content: {message.content[:50]}...")
            logger.info(f"Memory before: {len(memory.messages)} messages")
            
            memory.add_message(message)
            
            # Update current context based on message
            await self._update_session_context(memory, message)
            
            # Update cache
            cache_key = f"{user_id}_{session_id}" if session_id else user_id
            self.active_sessions[cache_key] = memory
            
            # Save to database
            await self._save_short_term_memory(memory)
            
            # Check if we should create a conversation summary
            if memory.message_count >= 10 and memory.message_count % 5 == 0:
                await self._maybe_create_conversation_summary(memory)
            
            logger.info(f"Added message to memory for user {user_id}, total messages: {memory.message_count}")
            
        except Exception as e:
            logger.error(f"Failed to add message to memory for {user_id}: {str(e)}")
    
    async def _update_session_context(self, memory: ShortTermMemory, message: ChatMessage):
        """
        Update session context based on new message
        """
        # Extract entities and topics from message
        if message.entities:
            for entity in message.entities:
                if entity.get("type") == "product_category":
                    category = entity.get("value")
                    if category and category not in memory.active_topics:
                        memory.active_topics.append(category)
                
                elif entity.get("type") == "price_limit":
                    price = entity.get("value")
                    if price:
                        memory.current_context["budget_limit"] = price
        
        # Update intent
        if message.intent:
            memory.current_intent = message.intent
        
        # Update mood
        if message.sentiment:
            memory.current_mood = message.sentiment
        
        # Keep only last 5 active topics
        if len(memory.active_topics) > 5:
            memory.active_topics = memory.active_topics[-5:]
    
    async def _save_short_term_memory(self, memory: ShortTermMemory):
        """
        Save short-term memory to database
        """
        try:
            db = await get_mongodb()
            memory_dict = memory.dict()
            
            await db.short_term_memory.update_one(
                {"user_id": memory.user_id, "session_id": memory.session_id},
                {"$set": memory_dict},
                upsert=True
            )
            
        except Exception as e:
            logger.error(f"Failed to save short-term memory: {str(e)}")
    
    # ========================================
    # Long-Term Memory Management
    # ========================================
    
    async def get_long_term_memory(self, user_id: str) -> LongTermMemory:
        """
        Get long-term memory for user
        """
        try:
            db = await get_mongodb()
            memory_data = await db.long_term_memory.find_one({"user_id": user_id})
            
            if memory_data:
                return LongTermMemory(**memory_data)
            
            # Create new long-term memory
            memory = LongTermMemory(user_id=user_id)
            await self._save_long_term_memory(memory)
            
            logger.info(f"Created new long-term memory for user {user_id}")
            return memory
            
        except Exception as e:
            logger.error(f"Failed to get long-term memory for {user_id}: {str(e)}")
            return LongTermMemory(user_id=user_id)
    
    async def create_conversation_summary(self, user_id: str, short_term_memory: ShortTermMemory) -> ConversationSummary:
        """
        Create AI-generated conversation summary
        """
        try:
            # Prepare conversation text for AI analysis
            conversation_text = self._format_conversation_for_analysis(short_term_memory.messages)
            
            # Generate summary using AI
            summary_data = await self._generate_ai_summary(conversation_text, user_id)
            
            # Create conversation summary
            summary = ConversationSummary(
                user_id=user_id,
                session_id=short_term_memory.session_id,
                message_count=short_term_memory.message_count,
                duration_minutes=int((short_term_memory.last_activity - short_term_memory.session_start).total_seconds() / 60),
                **summary_data
            )
            
            # Save to long-term memory
            long_term_memory = await self.get_long_term_memory(user_id)
            long_term_memory.add_conversation_summary(summary)
            await self._save_long_term_memory(long_term_memory)
            
            logger.info(f"Created conversation summary for user {user_id}")
            return summary
            
        except Exception as e:
            logger.error(f"Failed to create conversation summary for {user_id}: {str(e)}")
            raise MemoryAnalysisError(f"Summary creation failed: {str(e)}")
    
    async def _generate_ai_summary(self, conversation_text: str, user_id: str) -> Dict[str, Any]:
        """
        Generate AI summary of conversation
        """
        try:
            prompt = f"""
            Analyze this customer service conversation and provide a comprehensive summary:

            Conversation:
            {conversation_text}

            Please provide a JSON response with the following structure:
            {{
                "summary": "Brief 2-3 sentence summary of the conversation",
                "key_topics": ["topic1", "topic2", "topic3"],
                "products_discussed": ["product1", "product2"],
                "decisions_made": ["decision1", "decision2"],
                "unresolved_issues": ["issue1", "issue2"],
                "sentiment_analysis": {{"positive": 0.7, "neutral": 0.2, "negative": 0.1}},
                "purchase_intent_level": 7,
                "satisfaction_level": 8,
                "important_preferences_discovered": {{"preference_key": "preference_value"}},
                "behavioral_insights": ["insight1", "insight2"],
                "communication_patterns": {{"style": "casual", "detail_level": "high"}},
                "follow_up_needed": true,
                "follow_up_topics": ["topic1", "topic2"]
            }}
            
            Focus on actionable insights and patterns that would help in future conversations.
            """
            
            response = await self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert customer service analyst. Provide detailed, actionable conversation analysis."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            # Parse AI response
            import json
            summary_json = response.choices[0].message.content
            summary_data = json.loads(summary_json)
            
            return summary_data
            
        except Exception as e:
            logger.error(f"Failed to generate AI summary: {str(e)}")
            # Return basic summary if AI fails
            return {
                "summary": "Conversation completed",
                "key_topics": [],
                "products_discussed": [],
                "decisions_made": [],
                "unresolved_issues": [],
                "sentiment_analysis": {"neutral": 1.0},
                "purchase_intent_level": 5,
                "satisfaction_level": 5,
                "important_preferences_discovered": {},
                "behavioral_insights": [],
                "communication_patterns": {},
                "follow_up_needed": False,
                "follow_up_topics": []
            }
    
    async def _maybe_create_conversation_summary(self, memory: ShortTermMemory):
        """
        Check if conversation should be summarized
        """
        # Create summary every 10 messages or after 15 minutes of inactivity
        should_summarize = (
            memory.message_count >= 10 and 
            memory.message_count % 10 == 0
        ) or (
            datetime.now() - memory.last_activity > timedelta(minutes=15)
        )
        
        if should_summarize:
            try:
                await self.create_conversation_summary(memory.user_id, memory)
            except Exception as e:
                logger.error(f"Failed to create conversation summary: {str(e)}")
    
    async def _save_long_term_memory(self, memory: LongTermMemory):
        """
        Save long-term memory to database
        """
        try:
            db = await get_mongodb()
            memory_dict = memory.dict()
            
            await db.long_term_memory.update_one(
                {"user_id": memory.user_id},
                {"$set": memory_dict},
                upsert=True
            )
            
        except Exception as e:
            logger.error(f"Failed to save long-term memory: {str(e)}")
    
    # ========================================
    # Personality Memory Management
    # ========================================
    
    async def get_personality_memory(self, user_id: str) -> PersonalityMemory:
        """
        Get personality memory for user
        """
        try:
            db = await get_mongodb()
            memory_data = await db.personality_memory.find_one({"user_id": user_id})
            
            if memory_data:
                return PersonalityMemory(**memory_data)
            
            # Create new personality memory
            memory = PersonalityMemory(user_id=user_id)
            await self._save_personality_memory(memory)
            
            logger.info(f"Created new personality memory for user {user_id}")
            return memory
            
        except Exception as e:
            logger.error(f"Failed to get personality memory for {user_id}: {str(e)}")
            return PersonalityMemory(user_id=user_id)
    
    async def update_personality_from_conversation(self, user_id: str, messages: List[ChatMessage]):
        """
        Update personality memory based on conversation patterns
        """
        try:
            personality = await self.get_personality_memory(user_id)
            
            # Analyze communication style
            style_insights = await self._analyze_communication_style(messages)
            
            # Analyze shopping behavior
            shopping_insights = await self._analyze_shopping_behavior(messages)
            
            # Apply insights to personality
            personality = self._apply_personality_insights(personality, style_insights, shopping_insights)
            
            # Update metadata
            personality.last_personality_update = datetime.now()
            personality.data_points_collected += len(messages)
            personality.update_confidence()
            
            # Save updated personality
            await self._save_personality_memory(personality)
            
            logger.info(f"Updated personality memory for user {user_id}, confidence: {personality.confidence_score:.2f}")
            
        except Exception as e:
            logger.error(f"Failed to update personality for {user_id}: {str(e)}")
    
    async def _analyze_communication_style(self, messages: List[ChatMessage]) -> Dict[str, Any]:
        """
        Analyze user's communication style from messages
        """
        user_messages = [msg for msg in messages if msg.role == MessageRole.USER]
        
        if not user_messages:
            return {}
        
        insights = {}
        
        # Analyze message length
        total_length = sum(len(msg.content) for msg in user_messages)
        avg_length = total_length / len(user_messages)
        
        if avg_length < 50:
            insights["preferred_response_length"] = ResponseLength.BRIEF
        elif avg_length > 150:
            insights["preferred_response_length"] = ResponseLength.COMPREHENSIVE
        else:
            insights["preferred_response_length"] = ResponseLength.DETAILED
        
        # Analyze formality
        casual_indicators = sum(1 for msg in user_messages if any(word in msg.content.lower() for word in ["hey", "hi", "thanks", "cool", "awesome"]))
        formal_indicators = sum(1 for msg in user_messages if any(word in msg.content.lower() for word in ["please", "thank you", "could you", "would you"]))
        
        if casual_indicators > formal_indicators:
            insights["communication_style"] = CommunicationStyle.CASUAL
        elif formal_indicators > casual_indicators:
            insights["communication_style"] = CommunicationStyle.FORMAL
        else:
            insights["communication_style"] = CommunicationStyle.FRIENDLY
        
        # Analyze emoji usage
        emoji_count = sum(1 for msg in user_messages if any(char in msg.content for char in "😀😃😄😁😆😅😂🤣😊😇🙂🙃😉😌😍🥰😘😗😙😚😋😛😝😜🤪🤨🧐🤓"))
        insights["emoji_preference"] = emoji_count > 0
        
        return insights
    
    async def _analyze_shopping_behavior(self, messages: List[ChatMessage]) -> Dict[str, Any]:
        """
        Analyze user's shopping behavior from messages
        """
        user_messages = [msg for msg in messages if msg.role == MessageRole.USER]
        insights = {}
        
        # Analyze decision making style
        comparison_words = sum(1 for msg in user_messages if any(word in msg.content.lower() for word in ["compare", "vs", "versus", "difference", "better"]))
        quick_words = sum(1 for msg in user_messages if any(word in msg.content.lower() for word in ["quick", "fast", "now", "immediately"]))
        research_words = sum(1 for msg in user_messages if any(word in msg.content.lower() for word in ["reviews", "specs", "features", "details"]))
        
        if comparison_words > 2:
            insights["decision_making_style"] = DecisionMakingStyle.COMPARISON_FOCUSED
        elif research_words > 2:
            insights["decision_making_style"] = DecisionMakingStyle.ANALYTICAL
        elif quick_words > 1:
            insights["decision_making_style"] = DecisionMakingStyle.QUICK
        
        # Analyze price sensitivity
        price_words = sum(1 for msg in user_messages if any(word in msg.content.lower() for word in ["cheap", "budget", "affordable", "deal", "discount", "price"]))
        if price_words > 1:
            insights["price_sensitivity_level"] = 8  # High price sensitivity
        
        return insights
    
    def _apply_personality_insights(self, personality: PersonalityMemory, style_insights: Dict[str, Any], shopping_insights: Dict[str, Any]) -> PersonalityMemory:
        """
        Apply insights to personality memory with confidence weighting
        """
        # Apply communication style insights
        for key, value in style_insights.items():
            if hasattr(personality, key):
                setattr(personality, key, value)
        
        # Apply shopping behavior insights
        for key, value in shopping_insights.items():
            if hasattr(personality, key):
                setattr(personality, key, value)
        
        return personality
    
    async def _save_personality_memory(self, memory: PersonalityMemory):
        """
        Save personality memory to database
        """
        try:
            db = await get_mongodb()
            memory_dict = memory.dict()
            
            await db.personality_memory.update_one(
                {"user_id": memory.user_id},
                {"$set": memory_dict},
                upsert=True
            )
            
        except Exception as e:
            logger.error(f"Failed to save personality memory: {str(e)}")
    
    # ========================================
    # Memory Integration
    # ========================================
    
    async def get_complete_memory_context(self, user_id: str, session_id: Optional[str] = None) -> MemoryContext:
        """
        Get complete memory context for AI decision making
        """
        try:
            # Get all memory components
            short_term = await self.get_short_term_memory(user_id, session_id)
            long_term = await self.get_long_term_memory(user_id)
            personality = await self.get_personality_memory(user_id)
            
            # Create context
            context = MemoryContext(
                user_id=user_id,
                short_term=short_term,
                long_term=long_term,
                personality=personality
            )
            
            # Generate context summary
            context.context_summary = context.generate_ai_context()
            
            # Generate key insights
            context.key_insights = await self._generate_key_insights(short_term, long_term, personality)
            
            return context
            
        except Exception as e:
            logger.error(f"Failed to get memory context for {user_id}: {str(e)}")
            return MemoryContext(user_id=user_id)
    
    async def _generate_key_insights(self, short_term: ShortTermMemory, long_term: LongTermMemory, personality: PersonalityMemory) -> List[str]:
        """
        Generate key insights from all memory components
        """
        insights = []
        
        # Short-term insights
        if short_term.active_topics:
            insights.append(f"Currently interested in: {', '.join(short_term.active_topics[:3])}")
        
        # Long-term insights
        if long_term.recurring_topics:
            top_topics = sorted(long_term.recurring_topics.items(), key=lambda x: x[1], reverse=True)[:2]
            insights.append(f"Frequent interests: {', '.join([topic for topic, _ in top_topics])}")
        
        # Personality insights
        if personality.is_reliable():
            insights.append(f"Communication style: {personality.communication_style.value}")
            insights.append(f"Shopping behavior: {personality.shopping_persona.value}")
        
        return insights
    
    def _format_conversation_for_analysis(self, messages: List[ChatMessage]) -> str:
        """
        Format conversation messages for AI analysis
        """
        formatted_messages = []
        
        for msg in messages:
            role = "Customer" if msg.role == MessageRole.USER else "Assistant"
            formatted_messages.append(f"{role}: {msg.content}")
        
        return "\n".join(formatted_messages)
    
    # ========================================
    # Cleanup and Maintenance
    # ========================================
    
    async def cleanup_expired_sessions(self):
        """
        Clean up expired short-term memory sessions
        """
        try:
            # Clean up in-memory cache
            expired_sessions = [
                key for key, memory in self.active_sessions.items()
                if memory.is_expired(self.session_timeout_minutes)
            ]
            
            for key in expired_sessions:
                del self.active_sessions[key]
            
            # Clean up database
            db = await get_mongodb()
            cutoff_time = datetime.now() - timedelta(minutes=self.session_timeout_minutes)
            
            result = await db.short_term_memory.delete_many({
                "last_activity": {"$lt": cutoff_time}
            })
            
            if result.deleted_count > 0:
                logger.info(f"Cleaned up {result.deleted_count} expired memory sessions")
            
        except Exception as e:
            logger.error(f"Failed to cleanup expired sessions: {str(e)}")


# Global memory service instance
memory_service = MemoryService()