"""
Enhanced Notifications System

Comprehensive notification system for ChatGPT-style app with categories, priorities, and interactions.
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum
import uuid

class NotificationCategory(str, Enum):
    """Notification categories for organization"""
    BUSINESS_ALERTS = "business_alerts"       # Sales, inventory, performance
    AI_INSIGHTS = "ai_insights"               # AI-generated recommendations  
    SYSTEM_UPDATES = "system_updates"         # App updates, maintenance
    CUSTOMER_ACTIVITY = "customer_activity"   # New orders, reviews, inquiries
    MARKETING_OPPORTUNITIES = "marketing"     # Campaign suggestions, trends
    ACTION_REQUIRED = "action_required"       # Urgent items needing attention
    VOICE_ASSISTANT = "voice_assistant"       # Voice-related notifications
    CHAT_UPDATES = "chat_updates"            # Chat session and conversation updates

# Alias for backward compatibility
NotificationType = NotificationCategory

class NotificationPriority(str, Enum):
    """Notification priority levels"""
    LOW = "low"           # Blue dot, no sound
    NORMAL = "normal"     # Default notification
    HIGH = "high"         # Important, with sound
    URGENT = "urgent"     # Red, persistent, with vibration

class NotificationStatus(str, Enum):
    """Notification status"""
    UNREAD = "unread"
    READ = "read"
    DISMISSED = "dismissed"
    ACTED_UPON = "acted_upon"
    EXPIRED = "expired"

class NotificationAction(BaseModel):
    """Action button for notifications"""
    action_id: str
    label: str                           # "View Report", "Approve", "Contact Customer"
    action_type: str                     # "navigate", "api_call", "deep_link"
    action_data: Dict[str, Any] = Field(default_factory=dict)
    is_primary: bool = False            # Primary action (highlighted)
    requires_confirmation: bool = False  # Show confirmation dialog

class EnhancedNotification(BaseModel):
    """Enhanced notification model for ChatGPT-style app"""
    notification_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    owner_id: str
    
    # Content
    title: str
    message: str
    detailed_content: Optional[str] = None
    summary: Optional[str] = None        # Short summary for list view
    
    # Classification
    category: NotificationCategory
    priority: NotificationPriority = NotificationPriority.NORMAL
    status: NotificationStatus = NotificationStatus.UNREAD
    
    # Visual elements
    icon: str = "bell"                   # Icon identifier for Flutter
    color: str = "blue"                  # Notification accent color
    emoji: Optional[str] = None          # Optional emoji for visual appeal
    
    # Rich content
    has_attachment: bool = False
    attachment_type: Optional[str] = None        # "chart", "report", "image", "audio"
    attachment_data: Optional[Dict[str, Any]] = None
    
    # Interaction elements
    actions: List[NotificationAction] = Field(default_factory=list)
    deep_link: Optional[str] = None              # App navigation link
    external_link: Optional[str] = None          # External URL
    
    # Delivery & timing
    scheduled_for: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    is_persistent: bool = False                  # Stays until dismissed
    auto_dismiss_after: Optional[int] = None     # Auto-dismiss after N hours
    
    # Delivery settings
    send_push: bool = True
    send_email: bool = False
    send_sms: bool = False
    play_sound: bool = True
    vibrate: bool = False
    
    # Analytics and interaction tracking
    created_at: datetime = Field(default_factory=datetime.now)
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    opened_at: Optional[datetime] = None
    read_at: Optional[datetime] = None
    dismissed_at: Optional[datetime] = None
    acted_at: Optional[datetime] = None
    
    # Interaction data
    interaction_type: Optional[str] = None       # "dismissed", "action_taken", "deep_link_clicked"
    interaction_data: Dict[str, Any] = Field(default_factory=dict)
    view_count: int = 0
    
    # Business context
    related_conversation_id: Optional[str] = None
    related_session_id: Optional[str] = None
    triggered_by: str = "system"                 # "system", "ai", "user", "external"
    
    # AI-generated content
    ai_generated: bool = False
    ai_confidence: Optional[float] = None
    ai_reasoning: Optional[str] = None

    def mark_as_read(self):
        """Mark notification as read"""
        if self.status == NotificationStatus.UNREAD:
            self.status = NotificationStatus.READ
            self.read_at = datetime.now()
            self.view_count += 1
    
    def mark_as_dismissed(self):
        """Mark notification as dismissed"""
        self.status = NotificationStatus.DISMISSED
        self.dismissed_at = datetime.now()
    
    def mark_as_acted_upon(self, action_id: str, interaction_data: Dict[str, Any] = None):
        """Mark notification as acted upon"""
        self.status = NotificationStatus.ACTED_UPON
        self.acted_at = datetime.now()
        self.interaction_type = "action_taken"
        self.interaction_data = {
            "action_id": action_id,
            **(interaction_data or {})
        }
    
    def is_expired(self) -> bool:
        """Check if notification has expired"""
        if self.expires_at:
            return datetime.now() > self.expires_at
        if self.auto_dismiss_after:
            expiry_time = self.created_at + timedelta(hours=self.auto_dismiss_after)
            return datetime.now() > expiry_time
        return False

class NotificationPreferences(BaseModel):
    """User notification preferences"""
    owner_id: str
    
    # Category preferences
    category_enabled: Dict[str, bool] = Field(default_factory=lambda: {
        NotificationCategory.BUSINESS_ALERTS.value: True,
        NotificationCategory.AI_INSIGHTS.value: True,
        NotificationCategory.SYSTEM_UPDATES.value: True,
        NotificationCategory.CUSTOMER_ACTIVITY.value: True,
        NotificationCategory.MARKETING_OPPORTUNITIES.value: True,
        NotificationCategory.ACTION_REQUIRED.value: True,
        NotificationCategory.VOICE_ASSISTANT.value: True,
        NotificationCategory.CHAT_UPDATES.value: True
    })
    
    # Priority preferences
    priority_settings: Dict[str, Dict[str, bool]] = Field(default_factory=lambda: {
        NotificationPriority.LOW.value: {"push": False, "sound": False, "vibrate": False},
        NotificationPriority.NORMAL.value: {"push": True, "sound": True, "vibrate": False},
        NotificationPriority.HIGH.value: {"push": True, "sound": True, "vibrate": True},
        NotificationPriority.URGENT.value: {"push": True, "sound": True, "vibrate": True}
    })
    
    # Delivery preferences
    push_notifications_enabled: bool = True
    email_notifications_enabled: bool = True
    sms_notifications_enabled: bool = False
    
    # Timing preferences
    quiet_hours_enabled: bool = True
    quiet_hours_start: str = "22:00"
    quiet_hours_end: str = "08:00"
    weekend_notifications: bool = True
    
    # AI preferences
    ai_insights_frequency: str = "real_time"     # "real_time", "daily", "weekly"
    ai_recommendation_threshold: float = 0.7     # Minimum confidence for AI recommendations
    
    # Sound and vibration
    notification_sound: str = "default"          # Sound identifier
    vibration_pattern: str = "default"           # Vibration pattern
    
    # Advanced settings
    group_similar_notifications: bool = True
    auto_dismiss_read_after: int = 24           # Hours
    max_notifications_per_day: int = 50
    
    updated_at: datetime = Field(default_factory=datetime.now)

class NotificationTemplate(BaseModel):
    """Template for generating notifications"""
    template_id: str
    template_name: str
    category: NotificationCategory
    priority: NotificationPriority
    
    # Template content
    title_template: str                          # "New {order_type} order received"
    message_template: str                        # "Customer {customer_name} placed..."
    
    # Default settings
    default_icon: str = "bell"
    default_color: str = "blue"
    default_actions: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Trigger conditions
    trigger_events: List[str] = Field(default_factory=list)
    trigger_conditions: Dict[str, Any] = Field(default_factory=dict)
    
    # AI enhancement
    ai_enhance_content: bool = False             # Use AI to improve message
    ai_personalize: bool = False                # Personalize based on user data
    
    created_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = True

class NotificationBatch(BaseModel):
    """Batch of notifications for efficient delivery"""
    batch_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    owner_id: str
    
    notifications: List[EnhancedNotification]
    batch_type: str = "mixed"                   # "mixed", "category_grouped", "priority_grouped"
    
    # Batch metadata
    total_count: int
    unread_count: int
    high_priority_count: int
    action_required_count: int
    
    # Delivery info
    created_at: datetime = Field(default_factory=datetime.now)
    delivered_at: Optional[datetime] = None
    
    # Summary for UI
    summary_title: str = ""                     # "5 new notifications"
    summary_preview: str = ""                   # "New order, AI insights, and 3 more"

class NotificationAnalytics(BaseModel):
    """Analytics for notification performance"""
    owner_id: str
    date: datetime
    
    # Delivery metrics
    total_sent: int = 0
    total_delivered: int = 0
    total_opened: int = 0
    total_acted_upon: int = 0
    total_dismissed: int = 0
    
    # Category breakdown
    category_metrics: Dict[str, Dict[str, int]] = Field(default_factory=dict)
    
    # Priority breakdown
    priority_metrics: Dict[str, Dict[str, int]] = Field(default_factory=dict)
    
    # Timing metrics
    average_time_to_open: float = 0.0           # Seconds
    average_time_to_act: float = 0.0            # Seconds
    
    # Engagement metrics
    engagement_rate: float = 0.0                # (opened + acted) / delivered
    action_rate: float = 0.0                    # acted / delivered
    dismissal_rate: float = 0.0                 # dismissed / delivered

# Request/Response models for API

class CreateNotificationRequest(BaseModel):
    """Request to create a new notification"""
    title: str
    message: str
    category: NotificationCategory
    priority: NotificationPriority = NotificationPriority.NORMAL
    
    # Optional content
    detailed_content: Optional[str] = None
    icon: str = "bell"
    color: str = "blue"
    emoji: Optional[str] = None
    
    # Actions
    actions: List[NotificationAction] = Field(default_factory=list)
    deep_link: Optional[str] = None
    
    # Delivery settings
    send_push: bool = True
    schedule_for: Optional[datetime] = None
    expires_after_hours: Optional[int] = None
    
    # Context
    related_conversation_id: Optional[str] = None
    related_session_id: Optional[str] = None

class NotificationListResponse(BaseModel):
    """Response for notification list"""
    notifications: List[EnhancedNotification]
    total_count: int
    unread_count: int
    has_more: bool
    
    # Summary by category
    category_counts: Dict[str, int] = Field(default_factory=dict)
    priority_counts: Dict[str, int] = Field(default_factory=dict)
    
    # Pagination
    page: int = 1
    limit: int = 20
    next_page: Optional[int] = None

class NotificationInteractionRequest(BaseModel):
    """Request to record notification interaction"""
    interaction_type: str                       # "opened", "dismissed", "action_taken"
    action_id: Optional[str] = None
    interaction_data: Dict[str, Any] = Field(default_factory=dict)

class NotificationStatsResponse(BaseModel):
    """Notification statistics response"""
    total_notifications: int
    unread_count: int
    today_count: int
    this_week_count: int
    
    # Category breakdown
    categories: Dict[str, int]
    priorities: Dict[str, int]
    
    # Recent activity
    recent_activity: List[Dict[str, Any]]
    
    # Trends
    weekly_trend: List[int]                     # Count for last 7 days
    engagement_metrics: Dict[str, float]

class MobileNotification(BaseModel):
    """Mobile-specific notification model for Flutter app"""
    notification_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    owner_id: str
    title: str
    message: str
    notification_type: NotificationCategory
    priority: NotificationPriority = NotificationPriority.NORMAL
    
    # Mobile-specific fields
    icon: str = "bell"
    color: str = "blue"
    deep_link: Optional[str] = None
    data: Dict[str, Any] = Field(default_factory=dict)
    
    # Timing
    created_at: datetime = Field(default_factory=datetime.now)
    sent_at: Optional[datetime] = None
    opened_at: Optional[datetime] = None
    
    # Status
    is_read: bool = False
    is_delivered: bool = False
    
    def mark_as_read(self):
        """Mark notification as read"""
        self.is_read = True
        self.opened_at = datetime.now()
    
    def mark_as_delivered(self):
        """Mark notification as delivered"""
        self.is_delivered = True
        self.sent_at = datetime.now()