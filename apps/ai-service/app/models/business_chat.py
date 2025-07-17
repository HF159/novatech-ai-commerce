"""
Business Chat Models for Multi-Session Management

Handles multiple chat sessions for business owners with timeout and memory management.
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum
import uuid

class ChatSessionStatus(str, Enum):
    """Chat session status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    EXPIRED = "expired"
    ARCHIVED = "archived"

class BusinessChatSession(BaseModel):
    """Individual chat session model"""
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    owner_id: str
    session_name: str = Field(default="New Chat")
    status: ChatSessionStatus = ChatSessionStatus.ACTIVE
    created_at: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)
    expires_at: datetime = Field(default_factory=lambda: datetime.now() + timedelta(minutes=15))
    message_count: int = 0
    session_context: Dict[str, Any] = Field(default_factory=dict)
    
    # Business-specific context
    business_focus: Optional[str] = None  # "sales", "inventory", "customers", "analytics"
    priority_level: str = "normal"  # "low", "normal", "high", "urgent"
    
    def is_expired(self) -> bool:
        """Check if session has expired"""
        return datetime.now() > self.expires_at
    
    def extend_session(self):
        """Extend session by 15 minutes from now"""
        self.last_activity = datetime.now()
        self.expires_at = datetime.now() + timedelta(minutes=15)
    
    def update_activity(self):
        """Update last activity and extend if needed"""
        self.last_activity = datetime.now()
        if self.status == ChatSessionStatus.ACTIVE:
            self.extend_session()

class BusinessChatMessage(BaseModel):
    """Individual message within a chat session"""
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    owner_id: str
    role: str  # "user", "assistant", "system"
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    
    # AI response metadata
    processing_time: Optional[float] = None
    tokens_used: Optional[int] = None
    function_calls: List[Dict[str, Any]] = Field(default_factory=list)
    voice_enabled: bool = False
    voice_data: Optional[Dict[str, Any]] = None
    
    # Business context
    business_intent: Optional[str] = None  # "analytics", "orders", "inventory", "customers"
    priority: str = "normal"
    contains_action_items: bool = False

class BusinessMemoryProfile(BaseModel):
    """Business owner's memory profile and preferences"""
    owner_id: str
    business_name: str
    business_type: str  # "ecommerce", "retail", "wholesale", etc.
    
    # Business preferences
    preferred_metrics: List[str] = Field(default_factory=list)  # ["revenue", "orders", "customers"]
    notification_preferences: Dict[str, bool] = Field(default_factory=dict)
    communication_style: str = "professional"  # "casual", "professional", "technical"
    
    # AI interaction patterns
    frequently_asked_topics: List[str] = Field(default_factory=list)
    preferred_response_length: str = "medium"  # "short", "medium", "detailed"
    voice_preference: Optional[str] = None  # preferred voice ID
    
    # Business insights
    key_concerns: List[str] = Field(default_factory=list)
    business_goals: List[str] = Field(default_factory=list)
    pain_points: List[str] = Field(default_factory=list)
    
    # Updated timestamps
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class BusinessSettings(BaseModel):
    """Business settings and configuration"""
    owner_id: str
    business_name: str
    business_description: Optional[str] = None
    
    # Business details
    industry: Optional[str] = None
    business_size: str = "small"  # "micro", "small", "medium", "large"
    target_market: Optional[str] = None
    
    # AI configuration
    ai_personality: str = "professional"  # "friendly", "professional", "analytical"
    auto_notifications: bool = True
    notification_frequency: str = "real_time"  # "real_time", "hourly", "daily"
    
    # Voice settings
    preferred_voice_id: str = "21m00Tcm4TlvDq8ikWAM"  # Rachel (default)
    voice_speed: float = 1.0
    voice_enabled_by_default: bool = False
    
    # Email/notification settings
    email_notifications: bool = True
    push_notifications: bool = True
    marketing_automation: bool = True
    customer_outreach_enabled: bool = True
    
    # Business hours for notifications
    business_hours_start: str = "09:00"
    business_hours_end: str = "17:00"
    timezone: str = "UTC"
    
    # Thresholds and alerts
    low_inventory_threshold: int = 10
    high_value_order_threshold: float = 1000.0
    customer_service_priority_threshold: int = 24  # hours
    
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class BusinessNotification(BaseModel):
    """AI-generated notifications for business owners"""
    notification_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    owner_id: str
    notification_type: str  # "order", "inventory", "customer", "ai_insight", "marketing"
    
    title: str
    message: str
    priority: str = "normal"  # "low", "normal", "high", "urgent"
    
    # Action data
    action_required: bool = False
    action_type: Optional[str] = None  # "approve", "review", "contact_customer", "restock"
    action_data: Dict[str, Any] = Field(default_factory=dict)
    
    # Delivery settings
    send_push: bool = True
    send_email: bool = False
    send_sms: bool = False
    
    # Status tracking
    is_read: bool = False
    is_acted_upon: bool = False
    created_at: datetime = Field(default_factory=datetime.now)
    read_at: Optional[datetime] = None
    acted_at: Optional[datetime] = None

class CustomerEmailCampaign(BaseModel):
    """AI-generated email campaigns for customers"""
    campaign_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    owner_id: str
    campaign_name: str
    
    # Campaign details
    campaign_type: str  # "discount", "new_product", "restock", "seasonal", "personalized"
    target_audience: str  # "all", "vip", "new", "inactive", "specific_segment"
    
    # Email content (AI generated)
    subject_line: str
    email_content: str
    discount_code: Optional[str] = None
    discount_percentage: Optional[float] = None
    
    # Targeting
    customer_criteria: Dict[str, Any] = Field(default_factory=dict)
    estimated_recipients: int = 0
    
    # Schedule and status
    scheduled_for: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    status: str = "draft"  # "draft", "scheduled", "sending", "sent", "completed"
    
    # Results
    emails_sent: int = 0
    emails_opened: int = 0
    clicks: int = 0
    conversions: int = 0
    
    created_at: datetime = Field(default_factory=datetime.now)

# Request/Response models for API endpoints

class CreateChatSessionRequest(BaseModel):
    session_name: Optional[str] = None
    business_focus: Optional[str] = None

class ChatSessionResponse(BaseModel):
    session: BusinessChatSession
    message_count: int
    recent_messages: List[BusinessChatMessage]

class SendBusinessMessageRequest(BaseModel):
    session_id: str
    message: str
    voice_enabled: bool = False
    priority: str = "normal"

class BusinessMessageResponse(BaseModel):
    message: BusinessChatMessage
    ai_response: BusinessChatMessage
    session_updated: bool
    quota_info: Optional[Dict[str, Any]] = None

class UpdateBusinessSettingsRequest(BaseModel):
    business_name: Optional[str] = None
    business_description: Optional[str] = None
    industry: Optional[str] = None
    ai_personality: Optional[str] = None
    preferred_voice_id: Optional[str] = None
    notification_preferences: Optional[Dict[str, bool]] = None

class CreateNotificationRequest(BaseModel):
    notification_type: str
    title: str
    message: str
    priority: str = "normal"
    action_required: bool = False
    action_type: Optional[str] = None
    target_customers: Optional[List[str]] = None

class EmailCampaignRequest(BaseModel):
    campaign_name: str
    campaign_type: str
    target_audience: str
    custom_message: Optional[str] = None
    discount_percentage: Optional[float] = None
    schedule_for: Optional[datetime] = None