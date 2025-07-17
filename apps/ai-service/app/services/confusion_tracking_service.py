"""
Confusion Tracking Service

Tracks and analyzes user confusion patterns to improve AI responses
and identify areas where the system may be failing to understand users.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

from app.database.mongodb import get_mongodb
from app.config.settings_simple import settings

logger = logging.getLogger(__name__)


class ConfusionType(str, Enum):
    """Types of confusion that can be detected"""
    UNCLEAR_INTENT = "unclear_intent"
    REPEATED_QUESTION = "repeated_question" 
    CONTRADICTORY_REQUEST = "contradictory_request"
    FUNCTION_CALLING = "function_calling"
    PRODUCT_SEARCH = "product_search"
    ORDER_INQUIRY = "order_inquiry"
    NAVIGATION = "navigation"


@dataclass
class ConfusionEvent:
    """Represents a confusion event"""
    user_id: str
    session_id: str
    confusion_type: ConfusionType
    query: str
    context: str
    confidence_score: float
    timestamp: datetime
    resolved: bool = False
    resolution_method: Optional[str] = None


class ConfusionTrackingService:
    """
    Service for tracking and analyzing user confusion patterns
    """
    
    def __init__(self):
        self.confusion_threshold = 0.7  # Confidence threshold for confusion detection
        
    async def check_potential_confusion(
        self,
        user_id: str,
        query: str,
        context_type: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Check if the current query indicates potential user confusion
        
        Args:
            user_id: User identifier
            query: User's query
            context_type: Context where confusion might occur
            session_id: Current session identifier
            
        Returns:
            Dictionary with confusion analysis results
        """
        try:
            # Get recent conversation history
            recent_queries = await self._get_recent_queries(user_id, session_id)
            
            # Analyze for different types of confusion
            confusion_indicators = {
                "repeated_question": await self._check_repeated_questions(query, recent_queries),
                "unclear_intent": await self._check_unclear_intent(query),
                "contradictory_request": await self._check_contradictory_requests(query, recent_queries),
                "context_confusion": await self._check_context_confusion(query, context_type)
            }
            
            # Calculate overall confusion score
            confusion_score = max(confusion_indicators.values())
            is_confused = confusion_score > self.confusion_threshold
            
            # Log confusion event if detected
            if is_confused:
                await self._log_confusion_event(
                    user_id=user_id,
                    session_id=session_id or "unknown",
                    query=query,
                    context=context_type,
                    confusion_type=self._determine_primary_confusion_type(confusion_indicators),
                    confidence_score=confusion_score
                )
            
            return {
                "is_confused": is_confused,
                "confusion_score": confusion_score,
                "confusion_indicators": confusion_indicators,
                "suggested_clarification": await self._generate_clarification_suggestion(
                    query, confusion_indicators
                ) if is_confused else None
            }
            
        except Exception as e:
            logger.error(f"Error checking confusion for user {user_id}: {str(e)}")
            return {
                "is_confused": False,
                "confusion_score": 0.0,
                "confusion_indicators": {},
                "suggested_clarification": None
            }
    
    async def track_confusion_resolution(
        self,
        user_id: str,
        session_id: str,
        resolution_method: str,
        was_helpful: bool
    ) -> bool:
        """
        Track how confusion was resolved
        
        Args:
            user_id: User identifier
            session_id: Session identifier
            resolution_method: How the confusion was resolved
            was_helpful: Whether the resolution was helpful
            
        Returns:
            True if tracking was successful
        """
        try:
            db = await get_mongodb()
            
            # Update the most recent unresolved confusion event
            result = await db.confusion_events.update_one(
                {
                    "user_id": user_id,
                    "session_id": session_id,
                    "resolved": False
                },
                {
                    "$set": {
                        "resolved": True,
                        "resolution_method": resolution_method,
                        "was_helpful": was_helpful,
                        "resolved_at": datetime.now()
                    }
                },
                upsert=False
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"Error tracking confusion resolution: {str(e)}")
            return False
    
    async def get_user_confusion_patterns(
        self,
        user_id: str,
        days_back: int = 30
    ) -> Dict[str, Any]:
        """
        Get confusion patterns for a specific user
        
        Args:
            user_id: User identifier
            days_back: Number of days to look back
            
        Returns:
            Dictionary with user's confusion patterns
        """
        try:
            db = await get_mongodb()
            since_date = datetime.now() - timedelta(days=days_back)
            
            # Get confusion events for user
            events = await db.confusion_events.find({
                "user_id": user_id,
                "timestamp": {"$gte": since_date}
            }).to_list(length=None)
            
            if not events:
                return {
                    "total_events": 0,
                    "patterns": {},
                    "resolution_rate": 0.0,
                    "most_common_type": None
                }
            
            # Analyze patterns
            confusion_types = {}
            resolution_count = 0
            
            for event in events:
                confusion_type = event.get("confusion_type", "unknown")
                confusion_types[confusion_type] = confusion_types.get(confusion_type, 0) + 1
                
                if event.get("resolved", False):
                    resolution_count += 1
            
            return {
                "total_events": len(events),
                "patterns": confusion_types,
                "resolution_rate": resolution_count / len(events) if events else 0.0,
                "most_common_type": max(confusion_types, key=confusion_types.get) if confusion_types else None,
                "recent_events": events[-5:]  # Last 5 events
            }
            
        except Exception as e:
            logger.error(f"Error getting confusion patterns for user {user_id}: {str(e)}")
            return {
                "total_events": 0,
                "patterns": {},
                "resolution_rate": 0.0,
                "most_common_type": None
            }
    
    async def _get_recent_queries(
        self,
        user_id: str,
        session_id: Optional[str] = None,
        limit: int = 10
    ) -> List[str]:
        """Get recent queries from the user"""
        try:
            db = await get_mongodb()
            
            # Build query filter
            query_filter = {"user_id": user_id}
            if session_id:
                query_filter["session_id"] = session_id
            
            # Get recent messages
            messages = await db.conversations.find(
                query_filter,
                {"messages.content": 1, "messages.role": 1, "messages.timestamp": 1}
            ).sort("updated_at", -1).limit(5).to_list(length=None)
            
            # Extract user queries
            queries = []
            for conversation in messages:
                for message in conversation.get("messages", [])[-limit:]:
                    if message.get("role") == "user":
                        queries.append(message.get("content", ""))
            
            return queries[:limit]
            
        except Exception as e:
            logger.error(f"Error getting recent queries: {str(e)}")
            return []
    
    async def _check_repeated_questions(self, query: str, recent_queries: List[str]) -> float:
        """Check if the query is similar to recent queries"""
        if not recent_queries:
            return 0.0
        
        # Simple similarity check (in production, use more sophisticated methods)
        query_lower = query.lower()
        similarity_scores = []
        
        for prev_query in recent_queries:
            prev_lower = prev_query.lower()
            
            # Basic word overlap similarity
            query_words = set(query_lower.split())
            prev_words = set(prev_lower.split())
            
            if query_words and prev_words:
                overlap = len(query_words.intersection(prev_words))
                total = len(query_words.union(prev_words))
                similarity = overlap / total if total > 0 else 0.0
                similarity_scores.append(similarity)
        
        return max(similarity_scores) if similarity_scores else 0.0
    
    async def _check_unclear_intent(self, query: str) -> float:
        """Check if the query has unclear intent"""
        # Keywords that might indicate confusion
        confusion_keywords = [
            "i don't understand", "confused", "what do you mean", "help",
            "i'm lost", "not sure", "unclear", "don't get it", "explain"
        ]
        
        query_lower = query.lower()
        
        # Check for confusion keywords
        keyword_matches = sum(1 for keyword in confusion_keywords if keyword in query_lower)
        
        # Check for question marks (multiple might indicate confusion)
        question_marks = query.count("?")
        
        # Very short queries might indicate confusion
        word_count = len(query.split())
        
        # Calculate confusion score
        confusion_score = 0.0
        
        if keyword_matches > 0:
            confusion_score += min(keyword_matches * 0.3, 0.8)
        
        if question_marks > 1:
            confusion_score += 0.4
        
        if word_count < 3:
            confusion_score += 0.3
        
        return min(confusion_score, 1.0)
    
    async def _check_contradictory_requests(self, query: str, recent_queries: List[str]) -> float:
        """Check if the query contradicts recent requests"""
        if not recent_queries:
            return 0.0
        
        # This is a simplified implementation
        # In production, use NLP to detect contradictions
        
        contradictory_pairs = [
            (["buy", "purchase", "order"], ["cancel", "return", "refund"]),
            (["add to cart"], ["remove", "delete"]),
            (["yes", "confirm"], ["no", "cancel"])
        ]
        
        query_lower = query.lower()
        recent_text = " ".join(recent_queries).lower()
        
        for positive_words, negative_words in contradictory_pairs:
            has_positive_in_recent = any(word in recent_text for word in positive_words)
            has_negative_in_query = any(word in query_lower for word in negative_words)
            
            if has_positive_in_recent and has_negative_in_query:
                return 0.7
        
        return 0.0
    
    async def _check_context_confusion(self, query: str, context_type: str) -> float:
        """Check if the query doesn't match the expected context"""
        context_keywords = {
            "function_calling": ["product", "order", "search", "buy", "cart"],
            "product_search": ["find", "show", "search", "look for"],
            "order_inquiry": ["order", "purchase", "delivery", "status"],
            "navigation": ["go to", "navigate", "page", "section"]
        }
        
        if context_type not in context_keywords:
            return 0.0
        
        query_lower = query.lower()
        expected_keywords = context_keywords[context_type]
        
        # Check if query contains expected keywords for context
        keyword_matches = sum(1 for keyword in expected_keywords if keyword in query_lower)
        
        if keyword_matches == 0:
            return 0.6  # Moderate confusion if no context keywords found
        
        return 0.0
    
    def _determine_primary_confusion_type(self, confusion_indicators: Dict[str, float]) -> ConfusionType:
        """Determine the primary type of confusion"""
        max_indicator = max(confusion_indicators, key=confusion_indicators.get)
        
        type_mapping = {
            "repeated_question": ConfusionType.REPEATED_QUESTION,
            "unclear_intent": ConfusionType.UNCLEAR_INTENT,
            "contradictory_request": ConfusionType.CONTRADICTORY_REQUEST,
            "context_confusion": ConfusionType.FUNCTION_CALLING
        }
        
        return type_mapping.get(max_indicator, ConfusionType.UNCLEAR_INTENT)
    
    async def _generate_clarification_suggestion(
        self,
        query: str,
        confusion_indicators: Dict[str, float]
    ) -> str:
        """Generate a suggestion to help clarify user confusion"""
        max_indicator = max(confusion_indicators, key=confusion_indicators.get)
        
        suggestions = {
            "repeated_question": "It seems like you might be asking about something we discussed recently. Could you provide more details about what specific information you're looking for?",
            "unclear_intent": "I want to make sure I understand what you're looking for. Could you rephrase your question or provide more details?",
            "contradictory_request": "I notice this request might conflict with something you mentioned earlier. Could you clarify what you'd like me to help you with?",
            "context_confusion": "I'm not sure I understand the context of your request. Could you provide more details about what you're trying to accomplish?"
        }
        
        return suggestions.get(max_indicator, 
            "I want to make sure I provide the most helpful response. Could you provide a bit more detail about what you're looking for?")
    
    async def _log_confusion_event(
        self,
        user_id: str,
        session_id: str,
        query: str,
        context: str,
        confusion_type: ConfusionType,
        confidence_score: float
    ) -> bool:
        """Log a confusion event to the database"""
        try:
            db = await get_mongodb()
            
            confusion_event = {
                "user_id": user_id,
                "session_id": session_id,
                "confusion_type": confusion_type.value,
                "query": query,
                "context": context,
                "confidence_score": confidence_score,
                "timestamp": datetime.now(),
                "resolved": False
            }
            
            await db.confusion_events.insert_one(confusion_event)
            return True
            
        except Exception as e:
            logger.error(f"Error logging confusion event: {str(e)}")
            return False


# Create service instance
confusion_tracking_service = ConfusionTrackingService()