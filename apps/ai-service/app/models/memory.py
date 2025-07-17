"""
AI Memory System Models

Comprehensive 3-layer memory system for personalized AI interactions:
1. Short-term memory (session context)
2. Long-term memory (conversation summaries) 
3. User personality memory (deep personalization)
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, Field, field_validator
from enum import Enum
import uuid

from app.models.conversation import ChatMessage, SentimentType


class MemoryType(str, Enum):
    """Memory type enumeration"""
    SHORT_TERM = "short_term"
    LONG_TERM = "long_term"
    PERSONALITY = "personality"


class CommunicationStyle(str, Enum):
    """User communication style preferences"""
    FORMAL = "formal"
    CASUAL = "casual"
    TECHNICAL = "technical"
    FRIENDLY = "friendly"
    PROFESSIONAL = "professional"


class ResponseLength(str, Enum):
    """Preferred response length"""
    BRIEF = "brief"
    DETAILED = "detailed"
    COMPREHENSIVE = "comprehensive"


class ShoppingPersona(str, Enum):
    """Shopping behavior personas"""
    RESEARCHER = "researcher"
    IMPULSE_BUYER = "impulse_buyer"
    DEAL_HUNTER = "deal_hunter"
    BRAND_LOYAL = "brand_loyal"
    QUALITY_FOCUSED = "quality_focused"
    BUDGET_CONSCIOUS = "budget_conscious"


class DecisionMakingStyle(str, Enum):
    """How user makes purchasing decisions"""
    QUICK = "quick"
    ANALYTICAL = "analytical"
    SOCIAL_PROOF_DRIVEN = "social_proof_driven"
    COMPARISON_FOCUSED = "comparison_focused"
    RECOMMENDATION_DRIVEN = "recommendation_driven"


# ========================================
# Layer 1: Short-Term Memory (Session Context)
# ========================================

class ShortTermMemory(BaseModel):
    """
    Short-term memory for current session context
    Stores last 10-20 messages and immediate context
    """
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    
    # Message History (limited to 20 messages)
    messages: List[ChatMessage] = Field(default_factory=list, max_length=20)
    
    # Current Session Context
    current_context: Dict[str, Any] = Field(default_factory=dict)
    active_topics: List[str] = Field(default_factory=list)
    current_intent: Optional[str] = None
    
    # Shopping Context
    shopping_cart_context: Dict[str, Any] = Field(default_factory=dict)
    last_recommendations: List[Dict[str, Any]] = Field(default_factory=list)
    products_viewed_this_session: List[str] = Field(default_factory=list)
    current_search_context: Optional[Dict[str, Any]] = None
    
    # Session Metadata
    session_start: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)
    message_count: int = 0
    
    # Temporary User State
    current_mood: Optional[SentimentType] = None
    engagement_level: int = Field(default=5, ge=1, le=10)
    
    def add_message(self, message: ChatMessage):
        """Add message to short-term memory with automatic cleanup"""
        self.messages.append(message)
        self.message_count += 1
        self.last_activity = datetime.now()
        
        # Keep only last 20 messages
        if len(self.messages) > 20:
            self.messages = self.messages[-20:]
    
    def get_recent_context(self, limit: int = 5) -> List[ChatMessage]:
        """Get most recent messages for context"""
        return self.messages[-limit:]
    
    def is_expired(self, timeout_minutes: int = 30) -> bool:
        """Check if session has expired"""
        return datetime.now() - self.last_activity > timedelta(minutes=timeout_minutes)
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "sess_123",
                "user_id": "user_456",
                "current_context": {
                    "looking_for": "headphones",
                    "budget_range": {"min": 50, "max": 200},
                    "preferred_brands": ["Sony", "Bose"]
                },
                "active_topics": ["wireless_headphones", "noise_cancellation"],
                "current_intent": "product_comparison",
                "message_count": 12,
                "engagement_level": 8
            }
        }


# ========================================
# Layer 2: Long-Term Memory (Conversation Summaries)
# ========================================

class ConversationSummary(BaseModel):
    """
    Long-term memory storing conversation summaries
    Created after each conversation session
    """
    conversation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    session_id: str
    
    # Conversation Overview
    date: datetime = Field(default_factory=datetime.now)
    duration_minutes: Optional[int] = None
    message_count: int = 0
    
    # AI-Generated Summary
    summary: str  # Comprehensive conversation summary
    key_topics: List[str] = Field(default_factory=list)
    products_discussed: List[str] = Field(default_factory=list)
    decisions_made: List[str] = Field(default_factory=list)
    unresolved_issues: List[str] = Field(default_factory=list)
    
    # Analytics
    sentiment_analysis: Dict[str, float] = Field(default_factory=dict)
    purchase_intent_level: int = Field(default=5, ge=1, le=10)
    satisfaction_level: int = Field(default=5, ge=1, le=10)
    
    # Learning Points
    important_preferences_discovered: Dict[str, Any] = Field(default_factory=dict)
    behavioral_insights: List[str] = Field(default_factory=list)
    communication_patterns: Dict[str, Any] = Field(default_factory=dict)
    
    # Future Context
    follow_up_needed: bool = False
    follow_up_topics: List[str] = Field(default_factory=list)
    scheduled_reminders: List[Dict[str, Any]] = Field(default_factory=list)
    
    class Config:
        json_schema_extra = {
            "example": {
                "conversation_id": "conv_789",
                "user_id": "user_456",
                "summary": "User searched for wireless headphones, compared Sony and Bose models, showed interest in noise cancellation features. Decided to think about Sony WH-1000XM5.",
                "key_topics": ["wireless_headphones", "noise_cancellation", "brand_comparison"],
                "products_discussed": ["Sony WH-1000XM5", "Bose QuietComfort 45"],
                "purchase_intent_level": 7,
                "important_preferences_discovered": {
                    "values_noise_cancellation": True,
                    "price_range": {"max": 300},
                    "brand_preference": "Sony"
                }
            }
        }


class LongTermMemory(BaseModel):
    """
    Complete long-term memory for a user
    Contains all conversation summaries and patterns
    """
    user_id: str
    
    # Conversation History
    conversation_summaries: List[ConversationSummary] = Field(default_factory=list)
    total_conversations: int = 0
    
    # Aggregated Patterns
    recurring_topics: Dict[str, int] = Field(default_factory=dict)
    favorite_products: List[str] = Field(default_factory=list)
    abandoned_carts: List[Dict[str, Any]] = Field(default_factory=list)
    purchase_history_context: List[str] = Field(default_factory=list)
    
    # Temporal Patterns
    preferred_conversation_times: List[str] = Field(default_factory=list)
    seasonal_preferences: Dict[str, List[str]] = Field(default_factory=dict)
    
    # Memory Metadata
    last_updated: datetime = Field(default_factory=datetime.now)
    
    def add_conversation_summary(self, summary: ConversationSummary):
        """Add new conversation summary and update patterns"""
        self.conversation_summaries.append(summary)
        self.total_conversations += 1
        self.last_updated = datetime.now()
        
        # Update recurring topics
        for topic in summary.key_topics:
            self.recurring_topics[topic] = self.recurring_topics.get(topic, 0) + 1
    
    def get_recent_summaries(self, limit: int = 5) -> List[ConversationSummary]:
        """Get most recent conversation summaries"""
        return sorted(self.conversation_summaries, key=lambda x: x.date, reverse=True)[:limit]


# ========================================
# Layer 3: User Personality Memory (Deep Profile)
# ========================================

class PersonalityMemory(BaseModel):
    """
    Deep user personality profile for personalized interactions
    Continuously updated based on conversation patterns
    """
    user_id: str
    
    # Communication Style Analysis
    communication_style: CommunicationStyle = CommunicationStyle.CASUAL
    preferred_response_length: ResponseLength = ResponseLength.DETAILED
    language_complexity: str = "moderate"  # "simple", "moderate", "advanced"
    emoji_preference: bool = True
    formality_level: int = Field(default=5, ge=1, le=10)
    
    # Shopping Behavior Profile
    shopping_persona: ShoppingPersona = ShoppingPersona.RESEARCHER
    decision_making_style: DecisionMakingStyle = DecisionMakingStyle.ANALYTICAL
    price_sensitivity_level: int = Field(default=5, ge=1, le=10)
    brand_loyalty_level: int = Field(default=5, ge=1, le=10)
    
    # Interests & Lifestyle
    lifestyle_indicators: List[str] = Field(default_factory=list)
    hobby_categories: List[str] = Field(default_factory=list)
    professional_context: Optional[str] = None
    family_context: Optional[str] = None
    
    # Interaction Patterns
    peak_activity_times: List[str] = Field(default_factory=list)
    session_length_preference: str = "varies"  # "quick", "extended", "varies"
    help_seeking_behavior: str = "exploratory"  # "direct", "exploratory", "comparison_focused"
    question_asking_frequency: int = Field(default=5, ge=1, le=10)
    
    # AI Relationship Dynamics
    trust_level: int = Field(default=5, ge=1, le=10)
    personalization_acceptance: int = Field(default=5, ge=1, le=10)
    feedback_frequency: int = Field(default=3, ge=1, le=10)
    preferred_ai_personality: str = "helpful"  # "helpful", "friendly", "professional", "enthusiastic"
    
    # Learning & Adaptation Metadata
    last_personality_update: datetime = Field(default_factory=datetime.now)
    confidence_score: float = Field(default=0.5, ge=0.0, le=1.0)
    data_points_collected: int = 0
    manual_overrides: Dict[str, Any] = Field(default_factory=dict)
    
    # Behavioral Insights
    patience_level: int = Field(default=5, ge=1, le=10)
    detail_orientation: int = Field(default=5, ge=1, le=10)
    spontaneity_level: int = Field(default=5, ge=1, le=10)
    
    def update_confidence(self):
        """Update confidence score based on data points collected"""
        if self.data_points_collected < 10:
            self.confidence_score = min(0.3, self.data_points_collected * 0.03)
        elif self.data_points_collected < 50:
            self.confidence_score = 0.3 + ((self.data_points_collected - 10) * 0.015)
        else:
            self.confidence_score = min(0.9, 0.9 - (0.1 / (1 + (self.data_points_collected - 50) * 0.01)))
    
    def is_reliable(self) -> bool:
        """Check if personality profile is reliable enough for decisions"""
        return self.confidence_score >= 0.4 and self.data_points_collected >= 15
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_456",
                "communication_style": "casual",
                "preferred_response_length": "detailed",
                "shopping_persona": "researcher",
                "decision_making_style": "analytical",
                "lifestyle_indicators": ["tech_enthusiast", "fitness_focused"],
                "trust_level": 8,
                "confidence_score": 0.75,
                "data_points_collected": 45
            }
        }


# ========================================
# Memory Integration Models
# ========================================

class MemoryContext(BaseModel):
    """
    Complete memory context for AI decision making
    Combines all three memory layers
    """
    user_id: str
    
    # Memory Components
    short_term: Optional[ShortTermMemory] = None
    long_term: Optional[LongTermMemory] = None
    personality: Optional[PersonalityMemory] = None
    
    # Context Generation
    generated_at: datetime = Field(default_factory=datetime.now)
    context_summary: str = ""
    key_insights: List[str] = Field(default_factory=list)
    
    def generate_ai_context(self) -> str:
        """Generate comprehensive context string for AI"""
        context_parts = []
        
        if self.personality:
            context_parts.append(f"User prefers {self.personality.communication_style.value} communication")
            context_parts.append(f"Shopping persona: {self.personality.shopping_persona.value}")
            
        if self.short_term:
            if self.short_term.active_topics:
                context_parts.append(f"Currently discussing: {', '.join(self.short_term.active_topics)}")
            
        if self.long_term:
            recent_topics = list(self.long_term.recurring_topics.keys())[:3]
            if recent_topics:
                context_parts.append(f"Recent interests: {', '.join(recent_topics)}")
        
        return " | ".join(context_parts)
    
    def get_personalization_level(self) -> float:
        """Get overall personalization confidence level"""
        if not self.personality:
            return 0.0
        return self.personality.confidence_score


class MemoryUpdate(BaseModel):
    """
    Model for updating memory components
    """
    memory_type: MemoryType
    user_id: str
    update_data: Dict[str, Any]
    trigger_event: str  # "message_received", "session_ended", "pattern_detected"
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    timestamp: datetime = Field(default_factory=datetime.now)