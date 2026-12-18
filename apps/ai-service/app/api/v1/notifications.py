"""
Enhanced Notifications API

Comprehensive notification management for ChatGPT-style app.
"""

import logging
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, HTTPException, Depends, Query, BackgroundTasks
from fastapi.responses import JSONResponse

from app.core.auth import get_current_user_id
from app.models.notifications import (
    EnhancedNotification, NotificationCategory, NotificationPriority, NotificationStatus,
    NotificationPreferences, NotificationListResponse, CreateNotificationRequest,
    NotificationInteractionRequest, NotificationStatsResponse, NotificationAction
)

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/", response_model=NotificationListResponse)
async def get_notifications(
    category: Optional[NotificationCategory] = None,
    priority: Optional[NotificationPriority] = None,
    status: Optional[NotificationStatus] = None,
    unread_only: bool = False,
    limit: int = Query(20, ge=1, le=100),
    page: int = Query(1, ge=1),
    user_id: str = Depends(get_current_user_id)
):
    """
    Get notifications with filtering and pagination
    
    Supports filtering by category, priority, status, and read/unread state.
    Perfect for displaying notifications in Flutter app.
    """
    try:
        # For now, return mock data - in production this would query MongoDB
        mock_notifications = _generate_mock_notifications(user_id)
        
        # Apply filters
        filtered_notifications = mock_notifications
        
        if category:
            filtered_notifications = [n for n in filtered_notifications if n.category == category]
        
        if priority:
            filtered_notifications = [n for n in filtered_notifications if n.priority == priority]
        
        if status:
            filtered_notifications = [n for n in filtered_notifications if n.status == status]
        
        if unread_only:
            filtered_notifications = [n for n in filtered_notifications if n.status == NotificationStatus.UNREAD]
        
        # Pagination
        offset = (page - 1) * limit
        paginated_notifications = filtered_notifications[offset:offset + limit]
        
        # Calculate counts
        total_count = len(filtered_notifications)
        unread_count = len([n for n in mock_notifications if n.status == NotificationStatus.UNREAD])
        
        # Category and priority counts
        category_counts = {}
        priority_counts = {}
        
        for notification in mock_notifications:
            category_counts[notification.category.value] = category_counts.get(notification.category.value, 0) + 1
            priority_counts[notification.priority.value] = priority_counts.get(notification.priority.value, 0) + 1
        
        return NotificationListResponse(
            notifications=paginated_notifications,
            total_count=total_count,
            unread_count=unread_count,
            has_more=offset + limit < total_count,
            category_counts=category_counts,
            priority_counts=priority_counts,
            page=page,
            limit=limit,
            next_page=page + 1 if offset + limit < total_count else None
        )
        
    except Exception as e:
        logger.error(f"Failed to get notifications: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/", response_model=EnhancedNotification)
async def create_notification(
    request: CreateNotificationRequest,
    background_tasks: BackgroundTasks,
    user_id: str = Depends(get_current_user_id)
):
    """
    Create a new notification
    
    Can be used by AI system to generate insights or by admin to send updates.
    """
    try:
        # Create notification
        notification = EnhancedNotification(
            owner_id=user_id,
            title=request.title,
            message=request.message,
            category=request.category,
            priority=request.priority,
            detailed_content=request.detailed_content,
            icon=request.icon,
            color=request.color,
            emoji=request.emoji,
            actions=request.actions,
            deep_link=request.deep_link,
            send_push=request.send_push,
            scheduled_for=request.schedule_for,
            related_conversation_id=request.related_conversation_id,
            related_session_id=request.related_session_id
        )
        
        # Set expiry if specified
        if request.expires_after_hours:
            notification.expires_at = datetime.now() + timedelta(hours=request.expires_after_hours)
        
        # In production, save to MongoDB here
        # await save_notification_to_db(notification)
        
        # Schedule delivery if needed
        if request.schedule_for:
            background_tasks.add_task(_schedule_notification_delivery, notification)
        else:
            background_tasks.add_task(_deliver_notification_immediately, notification)
        
        logger.info(f"Created notification {notification.notification_id} for user {user_id}")
        return notification
        
    except Exception as e:
        logger.error(f"Failed to create notification: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    user_id: str = Depends(get_current_user_id)
):
    """Mark a notification as read"""
    try:
        # In production, update in MongoDB
        # notification = await get_notification_from_db(notification_id, user_id)
        # if not notification:
        #     raise HTTPException(status_code=404, detail="Notification not found")
        # 
        # notification.mark_as_read()
        # await update_notification_in_db(notification)
        
        return {
            "success": True,
            "message": "Notification marked as read",
            "notification_id": notification_id,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to mark notification as read: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{notification_id}/dismiss")
async def dismiss_notification(
    notification_id: str,
    user_id: str = Depends(get_current_user_id)
):
    """Dismiss a notification"""
    try:
        # In production, update in MongoDB
        # notification = await get_notification_from_db(notification_id, user_id)
        # if not notification:
        #     raise HTTPException(status_code=404, detail="Notification not found")
        # 
        # notification.mark_as_dismissed()
        # await update_notification_in_db(notification)
        
        return {
            "success": True,
            "message": "Notification dismissed",
            "notification_id": notification_id,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to dismiss notification: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{notification_id}/interact")
async def record_notification_interaction(
    notification_id: str,
    interaction: NotificationInteractionRequest,
    user_id: str = Depends(get_current_user_id)
):
    """Record notification interaction for analytics"""
    try:
        # In production, update in MongoDB and record analytics
        # notification = await get_notification_from_db(notification_id, user_id)
        # if not notification:
        #     raise HTTPException(status_code=404, detail="Notification not found")
        # 
        # if interaction.interaction_type == "action_taken":
        #     notification.mark_as_acted_upon(interaction.action_id, interaction.interaction_data)
        # elif interaction.interaction_type == "dismissed":
        #     notification.mark_as_dismissed()
        # elif interaction.interaction_type == "opened":
        #     notification.mark_as_read()
        # 
        # await update_notification_in_db(notification)
        # await record_notification_analytics(notification, interaction)
        
        return {
            "success": True,
            "message": f"Interaction '{interaction.interaction_type}' recorded",
            "notification_id": notification_id,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to record notification interaction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/mark-all-read")
async def mark_all_notifications_read(
    category: Optional[NotificationCategory] = None,
    user_id: str = Depends(get_current_user_id)
):
    """Mark all notifications as read, optionally filtered by category"""
    try:
        # In production, update multiple notifications in MongoDB
        # filter_criteria = {"owner_id": user_id, "status": NotificationStatus.UNREAD}
        # if category:
        #     filter_criteria["category"] = category.value
        # 
        # update_result = await update_many_notifications(filter_criteria, {
        #     "status": NotificationStatus.READ,
        #     "read_at": datetime.now()
        # })
        
        updated_count = 5  # Mock value
        
        return {
            "success": True,
            "message": f"Marked {updated_count} notifications as read",
            "updated_count": updated_count,
            "category": category.value if category else "all",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to mark all notifications as read: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/categories")
async def get_notification_categories():
    """Get available notification categories with descriptions"""
    categories = [
        {
            "id": NotificationCategory.BUSINESS_ALERTS.value,
            "name": "Business Alerts",
            "description": "Sales, inventory, and performance alerts",
            "icon": "trending_up",
            "color": "blue"
        },
        {
            "id": NotificationCategory.AI_INSIGHTS.value,
            "name": "AI Insights",
            "description": "AI-generated recommendations and insights",
            "icon": "psychology",
            "color": "purple"
        },
        {
            "id": NotificationCategory.CUSTOMER_ACTIVITY.value,
            "name": "Customer Activity",
            "description": "New orders, reviews, and customer inquiries",
            "icon": "people",
            "color": "green"
        },
        {
            "id": NotificationCategory.ACTION_REQUIRED.value,
            "name": "Action Required",
            "description": "Urgent items requiring your attention",
            "icon": "priority_high",
            "color": "red"
        },
        {
            "id": NotificationCategory.VOICE_ASSISTANT.value,
            "name": "Voice Assistant",
            "description": "Voice processing and conversation updates",
            "icon": "mic",
            "color": "orange"
        },
        {
            "id": NotificationCategory.CHAT_UPDATES.value,
            "name": "Chat Updates",
            "description": "Conversation sessions and chat history",
            "icon": "chat",
            "color": "teal"
        }
    ]
    
    return {"categories": categories}

@router.get("/preferences", response_model=NotificationPreferences)
async def get_notification_preferences(
    user_id: str = Depends(get_current_user_id)
):
    """Get user's notification preferences"""
    try:
        # In production, get from MongoDB
        # preferences = await get_notification_preferences_from_db(user_id)
        # if not preferences:
        #     preferences = NotificationPreferences(owner_id=user_id)
        #     await save_notification_preferences_to_db(preferences)
        
        # Mock preferences
        preferences = NotificationPreferences(owner_id=user_id)
        
        return preferences
        
    except Exception as e:
        logger.error(f"Failed to get notification preferences: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/preferences", response_model=NotificationPreferences)
async def update_notification_preferences(
    preferences: NotificationPreferences,
    user_id: str = Depends(get_current_user_id)
):
    """Update user's notification preferences"""
    try:
        # Ensure owner_id matches authenticated user
        preferences.owner_id = user_id
        preferences.updated_at = datetime.now()
        
        # In production, save to MongoDB
        # await save_notification_preferences_to_db(preferences)
        
        logger.info(f"Updated notification preferences for user {user_id}")
        return preferences
        
    except Exception as e:
        logger.error(f"Failed to update notification preferences: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats", response_model=NotificationStatsResponse)
async def get_notification_stats(
    days: int = Query(7, ge=1, le=30),
    user_id: str = Depends(get_current_user_id)
):
    """Get notification statistics and analytics"""
    try:
        # In production, calculate from MongoDB data
        # stats = await calculate_notification_stats(user_id, days)
        
        # Mock stats
        stats = NotificationStatsResponse(
            total_notifications=42,
            unread_count=5,
            today_count=8,
            this_week_count=28,
            categories={
                "business_alerts": 15,
                "ai_insights": 12,
                "customer_activity": 8,
                "action_required": 4,
                "voice_assistant": 2,
                "chat_updates": 1
            },
            priorities={
                "low": 10,
                "normal": 25,
                "high": 6,
                "urgent": 1
            },
            recent_activity=[
                {"type": "created", "count": 3, "hour": 14},
                {"type": "opened", "count": 5, "hour": 13},
                {"type": "acted_upon", "count": 2, "hour": 12}
            ],
            weekly_trend=[4, 6, 3, 8, 5, 7, 9],  # Last 7 days
            engagement_metrics={
                "open_rate": 0.78,
                "action_rate": 0.45,
                "dismissal_rate": 0.23
            }
        )
        
        return stats
        
    except Exception as e:
        logger.error(f"Failed to get notification stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/cleanup")
async def cleanup_old_notifications(
    days_old: int = Query(30, ge=7, le=365),
    user_id: str = Depends(get_current_user_id)
):
    """Clean up old read notifications"""
    try:
        cutoff_date = datetime.now() - timedelta(days=days_old)
        
        # In production, delete from MongoDB
        # delete_result = await delete_old_notifications(user_id, cutoff_date)
        
        deleted_count = 15  # Mock value
        
        return {
            "success": True,
            "message": f"Cleaned up {deleted_count} old notifications",
            "deleted_count": deleted_count,
            "cutoff_date": cutoff_date.isoformat(),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to cleanup old notifications: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Helper functions

def _generate_mock_notifications(user_id: str) -> List[EnhancedNotification]:
    """Generate mock notifications for testing"""
    notifications = []
    
    # Business alert
    notifications.append(EnhancedNotification(
        owner_id=user_id,
        title="High Value Order Received",
        message="Customer John Smith placed a $1,250 order",
        category=NotificationCategory.BUSINESS_ALERTS,
        priority=NotificationPriority.HIGH,
        icon="trending_up",
        color="green",
        emoji="💰",
        actions=[
            NotificationAction(
                action_id="view_order",
                label="View Order",
                action_type="deep_link",
                action_data={"order_id": "12345"},
                is_primary=True
            )
        ],
        deep_link="/orders/12345",
        ai_generated=True,
        ai_confidence=0.95
    ))
    
    # AI insight
    notifications.append(EnhancedNotification(
        owner_id=user_id,
        title="Inventory Alert",
        message="iPhone 15 Pro stock is running low (3 units remaining)",
        category=NotificationCategory.AI_INSIGHTS,
        priority=NotificationPriority.NORMAL,
        icon="inventory",
        color="orange",
        emoji="📦",
        actions=[
            NotificationAction(
                action_id="reorder_stock",
                label="Reorder",
                action_type="api_call",
                action_data={"product_id": "iphone15pro"},
                is_primary=True
            ),
            NotificationAction(
                action_id="view_inventory",
                label="View Inventory",
                action_type="deep_link",
                action_data={"category": "phones"}
            )
        ],
        ai_generated=True,
        ai_confidence=0.88
    ))
    
    # Voice assistant update
    notifications.append(EnhancedNotification(
        owner_id=user_id,
        title="Voice Processing Complete",
        message="Your business analytics query has been processed",
        category=NotificationCategory.VOICE_ASSISTANT,
        priority=NotificationPriority.LOW,
        status=NotificationStatus.READ,
        icon="mic",
        color="blue",
        emoji="🎤",
        related_conversation_id="conv_123",
        triggered_by="ai"
    ))
    
    # Customer activity
    notifications.append(EnhancedNotification(
        owner_id=user_id,
        title="New Customer Review",
        message="Sarah Johnson left a 5-star review for MacBook Pro",
        category=NotificationCategory.CUSTOMER_ACTIVITY,
        priority=NotificationPriority.NORMAL,
        icon="star",
        color="yellow",
        emoji="⭐",
        actions=[
            NotificationAction(
                action_id="view_review",
                label="View Review",
                action_type="deep_link",
                action_data={"review_id": "rev_456"},
                is_primary=True
            ),
            NotificationAction(
                action_id="thank_customer",
                label="Thank Customer",
                action_type="api_call",
                action_data={"customer_id": "cust_789"}
            )
        ]
    ))
    
    # Action required
    notifications.append(EnhancedNotification(
        owner_id=user_id,
        title="Payment Issue",
        message="Order #12346 payment failed - customer needs assistance",
        category=NotificationCategory.ACTION_REQUIRED,
        priority=NotificationPriority.URGENT,
        icon="error",
        color="red",
        emoji="⚠️",
        is_persistent=True,
        actions=[
            NotificationAction(
                action_id="contact_customer",
                label="Contact Customer",
                action_type="deep_link",
                action_data={"customer_id": "cust_790", "order_id": "12346"},
                is_primary=True,
                requires_confirmation=True
            ),
            NotificationAction(
                action_id="view_order",
                label="View Order",
                action_type="deep_link",
                action_data={"order_id": "12346"}
            )
        ]
    ))
    
    return notifications

async def _schedule_notification_delivery(notification: EnhancedNotification):
    """Schedule notification delivery for later"""
    # In production, add to task queue (Celery, etc.)
    logger.info(f"Scheduled notification {notification.notification_id} for {notification.scheduled_for}")

async def _deliver_notification_immediately(notification: EnhancedNotification):
    """Deliver notification immediately"""
    # In production, send push notification, email, etc.
    logger.info(f"Delivered notification {notification.notification_id} immediately")