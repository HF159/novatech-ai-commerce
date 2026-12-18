"""
Advanced Business AI Memory System Models

Implements the dual variable memory system with notes for business AI:
- short_memory: Current conversation with full context
- long_memory: Historical summaries array
- business_settings: Business priorities and API preferences
- owner_personality: Communication style and patterns
- notes: AI-managed persistent memory
- business_hours: Flexible daily scheduling
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, Field, field_validator
from enum import Enum
import uuid


class MessageRole(str, Enum):
    """Message role enumeration"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class MessageType(str, Enum):
    """Message type enumeration"""
    TEXT = "text"
    VOICE_CALL = "voice_call"


class DecisionMakingStyle(str, Enum):
    """Business decision making patterns"""
    ANALYTICAL = "analytical"
    INTUITIVE = "intuitive"
    COLLABORATIVE = "collaborative"
    QUICK_ACTION = "quick_action"
    ANALYTICAL_WITH_QUICK_ACTION = "analytical_with_quick_action"


class DataFormat(str, Enum):
    """Preferred data presentation format"""
    NUMBERS_WITH_CONTEXT = "numbers_with_context"
    NUMBERS_WITH_CONTEXT_AND_TRENDS = "numbers_with_context_and_trends"
    VISUAL_CHARTS = "visual_charts"
    DETAILED_REPORTS = "detailed_reports"


class ResponseLength(str, Enum):
    """Preferred response length"""
    CONCISE = "concise"
    DETAILED = "detailed"
    COMPREHENSIVE = "comprehensive"
    CONCISE_BUT_COMPREHENSIVE = "concise_but_comprehensive"


class CommunicationTone(str, Enum):
    """Communication tone preferences"""
    PROFESSIONAL = "professional"
    PROFESSIONAL_FRIENDLY = "professional_friendly"
    CASUAL = "casual"
    FORMAL = "formal"


# ========================================
# Core Message Structure
# ========================================

class ConversationMessage(BaseModel):
    """Single message in conversation with full context"""
    timestamp: datetime = Field(default_factory=datetime.now)
    role: MessageRole
    content: str
    message_type: MessageType = MessageType.TEXT
    intent: Optional[str] = None
    data_accessed: List[str] = Field(default_factory=list)
    laravel_endpoints_used: List[str] = Field(default_factory=list)
    voice_call: bool = False
    processing_time: Optional[float] = None
    tokens_used: Optional[int] = None


# ========================================
# Short Memory (Current Conversation)
# ========================================

class ShortMemory(BaseModel):
    """Current conversation with full context"""
    current_conversation: List[ConversationMessage] = Field(default_factory=list)
    conversation_start: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)
    message_count: int = 0
    requires_summarization: bool = False


# ========================================
# Long Memory (Historical Summaries)
# ========================================

class LongMemorySummary(BaseModel):
    """Single historical summary period"""
    period: str  # e.g., "2024-01-01_to_2024-01-07"
    summary: str
    key_decisions: List[str] = Field(default_factory=list)
    topics_covered: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)


# ========================================
# Business Settings
# ========================================

class UrgentMatter(BaseModel):
    """Urgent business matter tracking"""
    matter: str
    priority: str  # "low", "medium", "high", "critical"
    created_at: datetime = Field(default_factory=datetime.now)
    resolved: bool = False


class BusinessContext(BaseModel):
    """Business context information"""
    business_type: str = "e-commerce"
    primary_products: List[str] = Field(default_factory=list)
    seasonal_patterns: List[str] = Field(default_factory=list)
    peak_hours: List[str] = Field(default_factory=list)
    critical_stock_levels: Dict[str, int] = Field(default_factory=dict)


class BusinessSettings(BaseModel):
    """Business-specific patterns and preferences"""
    key_metrics_focus: List[str] = Field(default_factory=list)
    business_priorities: List[str] = Field(default_factory=list)
    decision_making_patterns: DecisionMakingStyle = DecisionMakingStyle.ANALYTICAL
    preferred_data_format: DataFormat = DataFormat.NUMBERS_WITH_CONTEXT
    frequently_accessed_endpoints: Dict[str, int] = Field(default_factory=dict)
    business_context: BusinessContext = Field(default_factory=BusinessContext)
    urgent_matters_tracking: List[UrgentMatter] = Field(default_factory=list)


# ========================================
# Owner Personality
# ========================================

class ResponsePreferences(BaseModel):
    """Owner's response preferences"""
    length: ResponseLength = ResponseLength.DETAILED
    tone: CommunicationTone = CommunicationTone.PROFESSIONAL_FRIENDLY
    detail_level: str = "high_for_numbers_moderate_for_explanations"


class InteractionPatterns(BaseModel):
    """Owner's interaction patterns"""
    preferred_times: List[str] = Field(default_factory=list)
    voice_usage: str = "mobile_and_urgent_matters"
    question_types: List[str] = Field(default_factory=list)
    decision_speed: str = "quick_after_data_review"


class LearningIndicators(BaseModel):
    """Learning indicators for AI improvement"""
    confusion_responses: List[str] = Field(default_factory=lambda: ["I didn't ask for that", "Can you be more specific"])
    satisfaction_indicators: List[str] = Field(default_factory=lambda: ["Perfect", "Exactly what I needed", "Great"])


class OwnerPersonality(BaseModel):
    """Communication and interaction patterns"""
    communication_style: str = "Direct and data-driven. Prefers specific numbers and actionable recommendations."
    response_preferences: ResponsePreferences = Field(default_factory=ResponsePreferences)
    interaction_patterns: InteractionPatterns = Field(default_factory=InteractionPatterns)
    learning_indicators: LearningIndicators = Field(default_factory=LearningIndicators)


# ========================================
# Notes System
# ========================================

class Notes(BaseModel):
    """AI-managed persistent memory with careful handling"""
    api_preferences: List[str] = Field(default_factory=list)
    confusion_patterns: List[str] = Field(default_factory=list)
    learned_preferences: List[str] = Field(default_factory=list)
    business_insights: List[str] = Field(default_factory=list)
    notification_preferences: List[str] = Field(default_factory=list)


# ========================================
# Business Hours
# ========================================

class DaySchedule(BaseModel):
    """Daily business schedule"""
    start: Optional[str] = None  # "09:00"
    end: Optional[str] = None    # "17:00"
    closed: bool = False
    timezone: str = "UTC"


class BusinessHours(BaseModel):
    """Flexible daily scheduling"""
    monday: DaySchedule = Field(default_factory=lambda: DaySchedule(start="09:00", end="17:00"))
    tuesday: DaySchedule = Field(default_factory=lambda: DaySchedule(start="09:00", end="17:00"))
    wednesday: DaySchedule = Field(default_factory=lambda: DaySchedule(start="09:00", end="17:00"))
    thursday: DaySchedule = Field(default_factory=lambda: DaySchedule(start="09:00", end="17:00"))
    friday: DaySchedule = Field(default_factory=lambda: DaySchedule(start="09:00", end="17:00"))
    saturday: DaySchedule = Field(default_factory=lambda: DaySchedule(start="10:00", end="14:00"))
    sunday: DaySchedule = Field(default_factory=lambda: DaySchedule(closed=True))
    last_updated: datetime = Field(default_factory=datetime.now)
    updated_by: str = "owner"  # "owner" or "ai"


# ========================================
# Complete Memory Document
# ========================================

class BusinessMemoryDocument(BaseModel):
    """Complete business owner memory profile document"""
    user_id: str
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    # Core Memory Components
    short_memory: ShortMemory = Field(default_factory=ShortMemory)
    long_memory: List[LongMemorySummary] = Field(default_factory=list)
    business_settings: BusinessSettings = Field(default_factory=BusinessSettings)
    owner_personality: OwnerPersonality = Field(default_factory=OwnerPersonality)
    notes: Notes = Field(default_factory=Notes)
    business_hours: BusinessHours = Field(default_factory=BusinessHours)
    
    # Optimization tracking
    last_optimization: Optional[datetime] = None
    optimization_count: int = 0

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "business_owner_uuid",
                "short_memory": {
                    "message_count": 8,
                    "requires_summarization": False
                },
                "business_settings": {
                    "key_metrics_focus": ["revenue", "inventory_turnover", "customer_retention"],
                    "business_priorities": ["inventory_optimization", "sales_growth"],
                    "decision_making_patterns": "analytical_with_quick_action"
                },
                "owner_personality": {
                    "communication_style": "Direct and data-driven. Prefers specific numbers and actionable recommendations.",
                    "response_preferences": {
                        "length": "concise_but_comprehensive",
                        "tone": "professional_friendly"
                    }
                },
                "notes": {
                    "api_preferences": [
                        "Owner prefers order stats over product lists when asking about performance"
                    ],
                    "learned_preferences": [
                        "Always include percentage changes in revenue reports"
                    ]
                }
            }
        }


# ========================================
# Memory Context for AI Processing
# ========================================

class MemoryContext(BaseModel):
    """Memory context provided to AI for each message"""
    short_memory: ShortMemory
    long_memory: List[LongMemorySummary]
    business_settings: BusinessSettings
    owner_personality: OwnerPersonality
    notes: Notes
    business_hours: BusinessHours
    
    def to_context_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for AI context"""
        return {
            "short_memory": self.short_memory.dict(),
            "long_memory": [summary.dict() for summary in self.long_memory],
            "business_settings": self.business_settings.dict(),
            "owner_personality": self.owner_personality.dict(),
            "notes": self.notes.dict(),
            "business_hours": self.business_hours.dict()
        }


# ========================================
# Memory Update Models
# ========================================

class MemoryUpdateResult(BaseModel):
    """Result of memory update operation"""
    success: bool
    updates_applied: Dict[str, Any] = Field(default_factory=dict)
    token_reduction: Optional[int] = None
    errors: List[str] = Field(default_factory=list)


class OptimizationResult(BaseModel):
    """Result of manual memory optimization"""
    status: str
    token_reduction: Optional[int] = None
    compression_ratio: Optional[float] = None
    variables_optimized: List[str] = Field(default_factory=list)
    completed_at: datetime = Field(default_factory=datetime.now)