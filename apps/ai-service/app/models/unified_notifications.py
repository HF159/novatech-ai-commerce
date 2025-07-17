"""
Unified Notifications System

Consolidates AI actions, notifications, and reports into a single collection
for simplified notification page management.
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, Field
from enum import Enum
import uuid

from app.models.notifications import NotificationCategory, NotificationPriority, NotificationStatus
from app.models.ai_actions import ActionType, ActionStatus, ActionPriority, OwnerMood


class UnifiedNotificationType(str, Enum):
    """Types of unified notifications"""
    # Regular notifications
    BUSINESS_ALERT = "business_alert"
    AI_INSIGHT = "ai_insight"
    SYSTEM_UPDATE = "system_update"
    CUSTOMER_ACTIVITY = "customer_activity"
    MARKETING_OPPORTUNITY = "marketing"
    VOICE_ASSISTANT = "voice_assistant"
    CHAT_UPDATE = "chat_update"
    
    # Action-based notifications (require approval)
    ACTION_REQUIRED = "action_required"
    ACTION_APPROVED = "action_approved"
    ACTION_REJECTED = "action_rejected"
    ACTION_COMPLETED = "action_completed"
    ACTION_FAILED = "action_failed"
    ACTION_EXPIRED = "action_expired"
    
    # Report notifications
    REPORT_GENERATED = "report_generated"
    REPORT_READY = "report_ready"


class NotificationActionType(str, Enum):
    """Action button types for notifications"""
    APPROVE = "approve"
    REJECT = "reject"
    VIEW = "view"
    DOWNLOAD = "download"
    NAVIGATE = "navigate"
    DISMISS = "dismiss"
    EXTEND_TIMEOUT = "extend_timeout"


class NotificationAction(BaseModel):
    """Action button for notifications"""
    action_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    label: str  # "Approve", "Reject", "View Report", "Download"
    action_type: NotificationActionType
    is_primary: bool = False
    requires_confirmation: bool = False
    confirmation_message: Optional[str] = None
    
    # Action data
    endpoint: Optional[str] = None  # API endpoint to call
    method: str = "POST"  # HTTP method
    payload: Dict[str, Any] = Field(default_factory=dict)
    deep_link: Optional[str] = None  # App navigation
    
    # Visual styling
    color: str = "blue"  # blue, green, red, gray
    icon: Optional[str] = None


class UnifiedNotification(BaseModel):
    """Unified notification model that includes actions, reports, and notifications"""
    # Core identification
    notification_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    owner_id: str
    
    # Content
    title: str
    message: str
    detailed_content: Optional[str] = None
    summary: Optional[str] = None
    
    # Type and classification
    notification_type: UnifiedNotificationType
    priority: NotificationPriority = NotificationPriority.NORMAL
    status: NotificationStatus = NotificationStatus.UNREAD
    
    # Visual elements
    icon: str = "bell"
    color: str = "blue"
    emoji: Optional[str] = None
    
    # Action-specific fields (when notification_type is ACTION_*)
    action_type: Optional[ActionType] = None
    action_status: Optional[ActionStatus] = None
    action_priority: Optional[ActionPriority] = None
    action_data: Optional[Dict[str, Any]] = None  # Coupon, email, report data
    action_preview: Optional[Dict[str, Any]] = None
    
    # Owner context (for actions)
    owner_request: Optional[str] = None
    ai_suggestion: Optional[str] = None
    detected_mood: Optional[OwnerMood] = None
    conversation_id: Optional[str] = None
    
    # Action workflow
    requires_approval: bool = False
    can_approve: bool = False
    can_reject: bool = False
    approval_buttons: List[NotificationAction] = Field(default_factory=list)
    
    # Approval details
    approved_at: Optional[datetime] = None
    approved_by: Optional[str] = None
    rejected_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    
    # Execution (for actions)
    executed_at: Optional[datetime] = None
    execution_result: Optional[Dict[str, Any]] = None
    execution_error: Optional[str] = None
    
    # Report-specific fields (when notification_type is REPORT_*)
    report_id: Optional[str] = None
    report_type: Optional[str] = None
    report_data: Optional[Dict[str, Any]] = None
    report_file_path: Optional[str] = None
    report_download_url: Optional[str] = None
    
    # Rich content and attachments
    has_attachment: bool = False
    attachment_type: Optional[str] = None  # "report", "chart", "document", "image"
    attachment_data: Optional[Dict[str, Any]] = None
    attachment_url: Optional[str] = None
    
    # Interactive elements
    actions: List[NotificationAction] = Field(default_factory=list)
    deep_link: Optional[str] = None
    external_link: Optional[str] = None
    
    # Timing and expiration
    created_at: datetime = Field(default_factory=datetime.now)
    scheduled_for: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    auto_dismiss_after: Optional[int] = None  # hours
    
    # Delivery tracking
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    opened_at: Optional[datetime] = None
    read_at: Optional[datetime] = None
    dismissed_at: Optional[datetime] = None
    acted_at: Optional[datetime] = None
    
    # Interaction tracking
    interaction_type: Optional[str] = None
    interaction_data: Dict[str, Any] = Field(default_factory=dict)
    view_count: int = 0
    
    # Context and relationships
    related_conversation_id: Optional[str] = None
    related_session_id: Optional[str] = None
    related_action_id: Optional[str] = None  # If this is about an action
    parent_notification_id: Optional[str] = None  # For follow-up notifications
    
    # AI metadata
    ai_generated: bool = False
    ai_confidence: Optional[float] = None
    ai_reasoning: Optional[str] = None
    triggered_by: str = "system"  # "system", "ai", "user", "external"
    
    # Mobile delivery settings
    send_push: bool = True
    send_email: bool = False
    play_sound: bool = True
    vibrate: bool = False
    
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
    
    def approve_action(self, approved_by: str):
        """Approve the action (if this is an action notification)"""
        if self.notification_type == UnifiedNotificationType.ACTION_REQUIRED:
            self.action_status = ActionStatus.APPROVED
            self.approved_at = datetime.now()
            self.approved_by = approved_by
            self.notification_type = UnifiedNotificationType.ACTION_APPROVED
            self.requires_approval = False
            self.can_approve = False
            self.can_reject = False
            # Update approval buttons
            self.approval_buttons = []
            self.mark_as_acted_upon("approve")
    
    def reject_action(self, rejected_by: str, reason: str = None):
        """Reject the action (if this is an action notification)"""
        if self.notification_type == UnifiedNotificationType.ACTION_REQUIRED:
            self.action_status = ActionStatus.REJECTED
            self.rejected_at = datetime.now()
            self.rejection_reason = reason
            self.notification_type = UnifiedNotificationType.ACTION_REJECTED
            self.requires_approval = False
            self.can_approve = False
            self.can_reject = False
            # Update approval buttons
            self.approval_buttons = []
            self.mark_as_acted_upon("reject", {"reason": reason})
    
    def mark_action_completed(self, execution_result: Dict[str, Any]):
        """Mark action as completed"""
        if self.action_status == ActionStatus.APPROVED:
            self.action_status = ActionStatus.COMPLETED
            self.executed_at = datetime.now()
            self.execution_result = execution_result
            self.notification_type = UnifiedNotificationType.ACTION_COMPLETED
    
    def mark_action_failed(self, error: str):
        """Mark action as failed"""
        if self.action_status == ActionStatus.APPROVED:
            self.action_status = ActionStatus.FAILED
            self.executed_at = datetime.now()
            self.execution_error = error
            self.notification_type = UnifiedNotificationType.ACTION_FAILED
    
    def is_expired(self) -> bool:
        """Check if notification has expired"""
        if self.expires_at:
            return datetime.now() > self.expires_at
        if self.auto_dismiss_after:
            expiry_time = self.created_at + timedelta(hours=self.auto_dismiss_after)
            return datetime.now() > expiry_time
        return False
    
    def get_display_status(self) -> str:
        """Get human-readable status for UI"""
        if self.notification_type == UnifiedNotificationType.ACTION_REQUIRED:
            if self.is_expired():
                return "Expired"
            return "Pending Approval"
        elif self.notification_type == UnifiedNotificationType.ACTION_APPROVED:
            return "Approved"
        elif self.notification_type == UnifiedNotificationType.ACTION_REJECTED:
            return "Rejected"
        elif self.notification_type == UnifiedNotificationType.ACTION_COMPLETED:
            return "Completed"
        elif self.notification_type == UnifiedNotificationType.ACTION_FAILED:
            return "Failed"
        elif self.notification_type == UnifiedNotificationType.REPORT_GENERATED:
            return "Report Ready"
        else:
            return self.status.value.title()
    
    def setup_action_approval_buttons(self):
        """Setup approval/rejection buttons for action notifications"""
        if (self.notification_type == UnifiedNotificationType.ACTION_REQUIRED and 
            self.requires_approval and not self.is_expired()):
            
            self.can_approve = True
            self.can_reject = True
            
            # Approve button
            approve_action = NotificationAction(
                label="Approve",
                action_type=NotificationActionType.APPROVE,
                is_primary=True,
                color="green",
                icon="check",
                endpoint=f"/api/v1/notifications/{self.notification_id}/approve",
                method="POST",
                payload={"approved": True}
            )
            
            # Reject button
            reject_action = NotificationAction(
                label="Reject",
                action_type=NotificationActionType.REJECT,
                requires_confirmation=True,
                confirmation_message="Are you sure you want to reject this action?",
                color="red",
                icon="close",
                endpoint=f"/api/v1/notifications/{self.notification_id}/approve",
                method="POST",
                payload={"approved": False}
            )
            
            # View details button
            view_action = NotificationAction(
                label="View Details",
                action_type=NotificationActionType.VIEW,
                color="blue",
                icon="eye",
                deep_link=f"/notifications/{self.notification_id}"
            )
            
            self.approval_buttons = [approve_action, reject_action, view_action]
            self.actions = self.approval_buttons


# Request/Response models

class CreateUnifiedNotificationRequest(BaseModel):
    """Request to create a unified notification"""
    title: str
    message: str
    notification_type: UnifiedNotificationType
    priority: NotificationPriority = NotificationPriority.NORMAL
    
    # Optional content
    detailed_content: Optional[str] = None
    summary: Optional[str] = None
    icon: str = "bell"
    color: str = "blue"
    emoji: Optional[str] = None
    
    # Action data (for ACTION_REQUIRED notifications)
    action_type: Optional[ActionType] = None
    action_data: Optional[Dict[str, Any]] = None
    requires_approval: bool = False
    expires_after_hours: Optional[int] = None
    
    # Report data (for REPORT_* notifications)
    report_id: Optional[str] = None
    report_type: Optional[str] = None
    report_data: Optional[Dict[str, Any]] = None
    
    # Context
    related_conversation_id: Optional[str] = None
    related_session_id: Optional[str] = None
    ai_reasoning: Optional[str] = None
    
    # Delivery settings
    send_push: bool = True
    schedule_for: Optional[datetime] = None


class NotificationApprovalRequest(BaseModel):
    """Request to approve/reject an action notification"""
    approved: bool
    rejection_reason: Optional[str] = None
    modifications: Optional[Dict[str, Any]] = None


class UnifiedNotificationListResponse(BaseModel):
    """Response for unified notification list"""
    notifications: List[UnifiedNotification]
    total_count: int
    unread_count: int
    pending_actions_count: int
    has_more: bool
    
    # Summary by type
    type_counts: Dict[str, int] = Field(default_factory=dict)
    priority_counts: Dict[str, int] = Field(default_factory=dict)
    action_status_counts: Dict[str, int] = Field(default_factory=dict)
    
    # Pagination
    page: int = 1
    limit: int = 20
    next_page: Optional[int] = None


class NotificationStatsResponse(BaseModel):
    """Unified notification statistics"""
    total_notifications: int
    unread_count: int
    pending_actions_count: int
    completed_actions_count: int
    rejected_actions_count: int
    reports_count: int
    
    # Time-based counts
    today_count: int
    this_week_count: int
    this_month_count: int
    
    # Type breakdown
    type_distribution: Dict[str, int]
    priority_distribution: Dict[str, int]
    action_status_distribution: Dict[str, int]
    
    # Recent activity
    recent_activity: List[Dict[str, Any]]
    
    # Engagement metrics
    avg_response_time_minutes: float
    approval_rate: float
    interaction_rate: float


# Helper functions

def create_action_notification(
    owner_id: str,
    action_type: ActionType,
    action_data: Dict[str, Any],
    title: str,
    message: str,
    ai_suggestion: str = None,
    priority: ActionPriority = ActionPriority.MEDIUM,
    expires_hours: int = 1
) -> UnifiedNotification:
    """Create a unified notification for an action requiring approval"""
    
    notification = UnifiedNotification(
        owner_id=owner_id,
        title=title,
        message=message,
        notification_type=UnifiedNotificationType.ACTION_REQUIRED,
        priority=NotificationPriority.HIGH if priority == ActionPriority.URGENT else NotificationPriority.NORMAL,
        action_type=action_type,
        action_status=ActionStatus.PENDING,
        action_priority=priority,
        action_data=action_data,
        ai_suggestion=ai_suggestion,
        requires_approval=True,
        expires_at=datetime.now() + timedelta(hours=expires_hours),
        icon="action_required",
        color="orange",
        emoji="⚡",
        ai_generated=True
    )
    
    # Setup approval buttons
    notification.setup_action_approval_buttons()
    
    return notification


def create_report_notification(
    owner_id: str,
    report_id: str,
    report_type: str,
    title: str,
    message: str,
    report_data: Dict[str, Any] = None,
    download_url: str = None
) -> UnifiedNotification:
    """Create a unified notification for a generated report"""
    
    notification = UnifiedNotification(
        owner_id=owner_id,
        title=title,
        message=message,
        notification_type=UnifiedNotificationType.REPORT_GENERATED,
        priority=NotificationPriority.NORMAL,
        report_id=report_id,
        report_type=report_type,
        report_data=report_data,
        report_download_url=download_url,
        has_attachment=True,
        attachment_type="report",
        icon="chart",
        color="blue",
        emoji="📊",
        ai_generated=True
    )
    
    # Add view/download actions
    if download_url:
        download_action = NotificationAction(
            label="Download Report",
            action_type=NotificationActionType.DOWNLOAD,
            is_primary=True,
            color="green",
            icon="download",
            external_link=download_url
        )
        notification.actions.append(download_action)
    
    view_action = NotificationAction(
        label="View Report",
        action_type=NotificationActionType.VIEW,
        color="blue",
        icon="eye",
        deep_link=f"/reports/{report_id}"
    )
    notification.actions.append(view_action)
    
    return notification


def create_business_alert_notification(
    owner_id: str,
    title: str,
    message: str,
    alert_data: Dict[str, Any] = None,
    priority: NotificationPriority = NotificationPriority.NORMAL
) -> UnifiedNotification:
    """Create a unified notification for business alerts"""
    
    return UnifiedNotification(
        owner_id=owner_id,
        title=title,
        message=message,
        notification_type=UnifiedNotificationType.BUSINESS_ALERT,
        priority=priority,
        attachment_data=alert_data,
        icon="warning" if priority == NotificationPriority.HIGH else "info",
        color="red" if priority == NotificationPriority.HIGH else "blue",
        emoji="⚠️" if priority == NotificationPriority.HIGH else "ℹ️"
    )