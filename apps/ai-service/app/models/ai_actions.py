"""
AI Actions Models

Models for AI-initiated actions that require owner approval including
coupon creation, email campaigns, and custom reports.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, List, Any, Union
from datetime import datetime, timedelta
from enum import Enum
import uuid


class ActionType(str, Enum):
    """Types of AI actions"""
    CREATE_COUPON = "create_coupon"
    SEND_EMAIL = "send_email"
    GENERATE_REPORT = "generate_report"
    CHAINED_ACTION = "chained_action"  # Multiple actions together


class ActionStatus(str, Enum):
    """Action approval status"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"
    COMPLETED = "completed"
    FAILED = "failed"


class ActionPriority(str, Enum):
    """Action priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class CouponType(str, Enum):
    """Types of coupons AI can create"""
    PERCENTAGE = "percentage"
    FIXED_AMOUNT = "fixed_amount"
    FREE_SHIPPING = "free_shipping"


class EmailTargetType(str, Enum):
    """Email campaign target types"""
    ALL_CUSTOMERS = "all_customers"
    RECENT_BUYERS = "recent_buyers"
    CART_ABANDONERS = "cart_abandoners"
    ONE_TIME_BUYERS = "one_time_buyers"
    FREQUENT_BUYERS = "frequent_buyers"
    SPECIFIC_EMAILS = "specific_emails"
    CUSTOM_SEGMENT = "custom_segment"


class ReportType(str, Enum):
    """Types of reports AI can generate"""
    SALES_SUMMARY = "sales_summary"
    CUSTOMER_ANALYSIS = "customer_analysis"
    PRODUCT_PERFORMANCE = "product_performance"
    INVENTORY_STATUS = "inventory_status"
    CONVERSATION_INSIGHTS = "conversation_insights"
    CUSTOM_QUERY = "custom_query"


class OwnerMood(str, Enum):
    """Detected owner mood/personality states"""
    HAPPY = "happy"
    SERIOUS = "serious"
    BUSY = "busy"
    FRUSTRATED = "frustrated"
    EXCITED = "excited"
    ANALYTICAL = "analytical"
    CASUAL = "casual"


# Coupon Action Models

class CouponParameters(BaseModel):
    """Parameters for coupon creation"""
    code: Optional[str] = None  # AI can generate if not specified
    discount_type: CouponType = CouponType.PERCENTAGE
    discount_value: float = Field(..., gt=0)
    minimum_order_amount: Optional[float] = None
    usage_limit: int = 1  # Always one use as specified
    expires_at: Optional[datetime] = None
    description: Optional[str] = None
    
    # AI reasoning
    ai_reasoning: Optional[str] = None
    suggested_by_ai: bool = False


class CouponAction(BaseModel):
    """Coupon creation action"""
    action_type: ActionType = ActionType.CREATE_COUPON
    parameters: CouponParameters
    preview_data: Optional[Dict[str, Any]] = None  # Laravel coupon preview
    estimated_impact: Optional[str] = None  # AI's impact assessment


# Email Campaign Models

class EmailTargeting(BaseModel):
    """Email campaign targeting parameters"""
    target_type: EmailTargetType
    specific_emails: Optional[List[str]] = None
    date_range: Optional[Dict[str, datetime]] = None  # For recent buyers, etc.
    custom_filters: Optional[Dict[str, Any]] = None
    estimated_recipients: Optional[int] = None


class EmailContent(BaseModel):
    """Email campaign content"""
    subject: str
    body: str
    call_to_action: Optional[str] = None
    include_coupon: bool = False
    coupon_code: Optional[str] = None
    
    # AI reasoning
    ai_reasoning: Optional[str] = None
    content_generated_by_ai: bool = False


class EmailAction(BaseModel):
    """Email campaign action"""
    action_type: ActionType = ActionType.SEND_EMAIL
    targeting: EmailTargeting
    content: EmailContent
    send_immediately: bool = False
    scheduled_at: Optional[datetime] = None
    preview_data: Optional[Dict[str, Any]] = None


# Report Generation Models

class ReportParameters(BaseModel):
    """Parameters for report generation"""
    report_type: ReportType
    date_range: Optional[Dict[str, datetime]] = None
    filters: Optional[Dict[str, Any]] = None
    format_preference: str = "summary"  # summary, detailed, visual
    conversation_context: Optional[str] = None  # If report is from conversation
    custom_query: Optional[str] = None
    
    # AI reasoning
    ai_reasoning: Optional[str] = None


class ReportData(BaseModel):
    """Generated report data"""
    title: str
    summary: str
    data: Dict[str, Any]
    insights: List[str] = []
    recommendations: List[str] = []
    generated_at: datetime = Field(default_factory=datetime.now)
    data_sources: List[str] = []  # Laravel, AI DB, etc.


class ReportAction(BaseModel):
    """Report generation action"""
    action_type: ActionType = ActionType.GENERATE_REPORT
    parameters: ReportParameters
    report_data: Optional[ReportData] = None
    save_to_notifications: bool = True


# Chained Actions Model

class ChainedAction(BaseModel):
    """Multiple actions executed together"""
    action_type: ActionType = ActionType.CHAINED_ACTION
    actions: List[Union[CouponAction, EmailAction, ReportAction]]
    execution_order: List[int]  # Order to execute actions
    stop_on_failure: bool = True


# Core Action Model

class AIAction(BaseModel):
    """Core AI action model"""
    action_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    owner_id: str
    conversation_id: Optional[str] = None
    
    # Action details
    action_type: ActionType
    action_data: Union[CouponAction, EmailAction, ReportAction, ChainedAction]
    
    # Owner context
    owner_request: Optional[str] = None  # What owner asked for
    ai_suggestion: Optional[str] = None  # AI's reasoning for suggestion
    detected_mood: Optional[OwnerMood] = None
    conversation_context: Optional[str] = None
    
    # Approval workflow
    status: ActionStatus = ActionStatus.PENDING
    priority: ActionPriority = ActionPriority.MEDIUM
    created_at: datetime = Field(default_factory=datetime.now)
    expires_at: datetime = Field(default_factory=lambda: datetime.now() + timedelta(hours=1))
    
    # Approval details
    approved_at: Optional[datetime] = None
    approved_by: Optional[str] = None
    rejection_reason: Optional[str] = None
    
    # Execution
    executed_at: Optional[datetime] = None
    execution_result: Optional[Dict[str, Any]] = None
    execution_error: Optional[str] = None
    
    # Tracking
    preview_generated: bool = False
    notification_sent: bool = False
    reminder_sent: bool = False


# Notification Models

class ActionNotification(BaseModel):
    """Notification for action approval"""
    notification_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    action_id: str
    owner_id: str
    
    # Notification content
    title: str
    message: str
    preview_data: Dict[str, Any]
    
    # Delivery
    notification_type: str = "action_approval"
    sent_at: datetime = Field(default_factory=datetime.now)
    read_at: Optional[datetime] = None
    action_taken_at: Optional[datetime] = None
    
    # Mobile push notification data
    push_notification_id: Optional[str] = None
    push_delivered: bool = False


# Owner Behavior Analysis

class OwnerBehaviorPattern(BaseModel):
    """Tracks owner behavior patterns for AI adaptation"""
    owner_id: str
    
    # Communication patterns
    typical_response_time: Optional[float] = None  # minutes
    preferred_communication_style: Optional[str] = None
    mood_indicators: Dict[str, List[str]] = {}
    
    # Action preferences
    approval_rate: float = 0.0
    preferred_action_types: List[ActionType] = []
    rejected_action_patterns: List[str] = []
    
    # Context preferences
    prefers_detailed_reasoning: bool = False
    likes_ai_suggestions: bool = True
    wants_impact_analysis: bool = True
    
    # Updated tracking
    last_updated: datetime = Field(default_factory=datetime.now)
    total_interactions: int = 0


# Response Models for API

class ActionPreviewResponse(BaseModel):
    """Response containing action preview"""
    action_id: str
    preview_type: str
    preview_data: Dict[str, Any]
    ai_reasoning: str
    estimated_impact: Optional[str] = None
    expires_at: datetime


class ActionApprovalRequest(BaseModel):
    """Request to approve/reject action"""
    action_id: str
    approved: bool
    rejection_reason: Optional[str] = None
    modifications: Optional[Dict[str, Any]] = None


class ActionStatusResponse(BaseModel):
    """Action status response"""
    action_id: str
    status: ActionStatus
    execution_result: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None


# Database Models

class SavedReport(BaseModel):
    """Saved report in notifications/database"""
    report_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    owner_id: str
    action_id: Optional[str] = None
    
    # Report content
    title: str
    content: str
    data: Dict[str, Any]
    report_type: ReportType
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.now)
    conversation_context: Optional[str] = None
    tags: List[str] = []
    
    # Access
    read_at: Optional[datetime] = None
    archived: bool = False


class ActionHistory(BaseModel):
    """Historical record of AI actions"""
    action_id: str
    owner_id: str
    action_type: ActionType
    
    # Execution details
    executed_successfully: bool
    execution_time: Optional[float] = None  # seconds
    impact_metrics: Optional[Dict[str, Any]] = None
    
    # Learning data
    owner_satisfaction: Optional[int] = None  # 1-5 rating
    ai_accuracy_score: Optional[float] = None
    follow_up_actions: List[str] = []
    
    # Timestamps
    created_at: datetime
    completed_at: Optional[datetime] = None