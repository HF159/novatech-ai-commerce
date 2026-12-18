"""
Unified Notifications API

Consolidated API for managing notifications, actions, and reports in a single interface.
Replaces separate ai_actions and notifications endpoints with unified approach.
"""

from fastapi import APIRouter, HTTPException, Depends, Query, Body
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import logging

from app.models.unified_notifications import (
    UnifiedNotification, UnifiedNotificationType, NotificationApprovalRequest,
    CreateUnifiedNotificationRequest, UnifiedNotificationListResponse,
    NotificationStatsResponse, create_action_notification, create_report_notification,
    create_business_alert_notification
)
from app.models.notifications import NotificationPriority, NotificationStatus
from app.models.ai_actions import ActionType, ActionStatus, ActionPriority
from app.models.user import UserRole
from app.api.deps import require_user, get_mongodb
from app.services.action_execution_service import action_execution_service

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.core.auth import TokenData


router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/", response_model=UnifiedNotificationListResponse)
async def get_unified_notifications(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    notification_type: Optional[UnifiedNotificationType] = Query(None, description="Filter by notification type"),
    status: Optional[NotificationStatus] = Query(None, description="Filter by status"),
    priority: Optional[NotificationPriority] = Query(None, description="Filter by priority"),
    action_status: Optional[ActionStatus] = Query(None, description="Filter by action status"),
    include_read: bool = Query(True, description="Include read notifications"),
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Get unified notifications list with filtering and pagination
    """
    try:
        # Build filter query
        filter_query = {"owner_id": user.user_id}
        
        if notification_type:
            filter_query["notification_type"] = notification_type.value
        
        if status:
            filter_query["status"] = status.value
        
        if priority:
            filter_query["priority"] = priority.value
            
        if action_status:
            filter_query["action_status"] = action_status.value
        
        if not include_read:
            filter_query["status"] = {"$ne": NotificationStatus.READ.value}
        
        # Calculate skip for pagination
        skip = (page - 1) * limit
        
        # Get notifications
        notifications_cursor = db.unified_notifications.find(filter_query).sort("created_at", -1).skip(skip).limit(limit)
        notifications_data = await notifications_cursor.to_list(length=limit)
        
        # Convert to UnifiedNotification objects
        notifications = []
        for notif_data in notifications_data:
            try:
                # Clean MongoDB ObjectId
                if "_id" in notif_data:
                    del notif_data["_id"]
                
                notification = UnifiedNotification(**notif_data)
                
                # Update approval buttons for action notifications
                if (notification.notification_type == UnifiedNotificationType.ACTION_REQUIRED and
                    notification.requires_approval and not notification.is_expired()):
                    notification.setup_action_approval_buttons()
                
                notifications.append(notification)
            except Exception as e:
                logger.warning(f"Failed to parse notification {notif_data.get('notification_id')}: {str(e)}")
                continue
        
        # Get total count
        total_count = await db.unified_notifications.count_documents(filter_query)
        
        # Get unread count
        unread_count = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "status": NotificationStatus.UNREAD.value
        })
        
        # Get pending actions count
        pending_actions_count = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "notification_type": UnifiedNotificationType.ACTION_REQUIRED.value,
            "action_status": ActionStatus.PENDING.value,
            "expires_at": {"$gte": datetime.now()}
        })
        
        # Calculate has_more
        has_more = (skip + limit) < total_count
        next_page = page + 1 if has_more else None
        
        # Get type counts
        type_pipeline = [
            {"$match": {"owner_id": user.user_id}},
            {"$group": {"_id": "$notification_type", "count": {"$sum": 1}}}
        ]
        type_counts_data = await db.unified_notifications.aggregate(type_pipeline).to_list(length=None)
        type_counts = {item["_id"]: item["count"] for item in type_counts_data}
        
        # Get priority counts
        priority_pipeline = [
            {"$match": {"owner_id": user.user_id}},
            {"$group": {"_id": "$priority", "count": {"$sum": 1}}}
        ]
        priority_counts_data = await db.unified_notifications.aggregate(priority_pipeline).to_list(length=None)
        priority_counts = {item["_id"]: item["count"] for item in priority_counts_data}
        
        # Get action status counts
        action_status_pipeline = [
            {"$match": {"owner_id": user.user_id, "action_status": {"$exists": True}}},
            {"$group": {"_id": "$action_status", "count": {"$sum": 1}}}
        ]
        action_status_counts_data = await db.unified_notifications.aggregate(action_status_pipeline).to_list(length=None)
        action_status_counts = {item["_id"]: item["count"] for item in action_status_counts_data}
        
        return UnifiedNotificationListResponse(
            notifications=notifications,
            total_count=total_count,
            unread_count=unread_count,
            pending_actions_count=pending_actions_count,
            has_more=has_more,
            type_counts=type_counts,
            priority_counts=priority_counts,
            action_status_counts=action_status_counts,
            page=page,
            limit=limit,
            next_page=next_page
        )
        
    except Exception as e:
        logger.error(f"Failed to get unified notifications: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve notifications")


@router.get("/{notification_id}")
async def get_notification_details(
    notification_id: str,
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Get detailed view of a specific notification
    """
    try:
        # Get notification
        notification_data = await db.unified_notifications.find_one({
            "notification_id": notification_id,
            "owner_id": user.user_id
        })
        
        if not notification_data:
            raise HTTPException(status_code=404, detail="Notification not found")
        
        # Clean MongoDB ObjectId
        if "_id" in notification_data:
            del notification_data["_id"]
        
        notification = UnifiedNotification(**notification_data)
        
        # Setup approval buttons if needed
        if (notification.notification_type == UnifiedNotificationType.ACTION_REQUIRED and
            notification.requires_approval and not notification.is_expired()):
            notification.setup_action_approval_buttons()
        
        # Mark as read if unread
        if notification.status == NotificationStatus.UNREAD:
            notification.mark_as_read()
            await db.unified_notifications.update_one(
                {"notification_id": notification_id},
                {"$set": {
                    "status": notification.status.value,
                    "read_at": notification.read_at,
                    "view_count": notification.view_count
                }}
            )
        
        return notification
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get notification details: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve notification details")


@router.post("/{notification_id}/approve")
async def approve_or_reject_action(
    notification_id: str,
    approval_request: NotificationApprovalRequest,
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Approve or reject an action notification
    """
    try:
        # Get notification
        notification_data = await db.unified_notifications.find_one({
            "notification_id": notification_id,
            "owner_id": user.user_id
        })
        
        if not notification_data:
            raise HTTPException(status_code=404, detail="Notification not found")
        
        # Clean MongoDB ObjectId
        if "_id" in notification_data:
            del notification_data["_id"]
        
        notification = UnifiedNotification(**notification_data)
        
        # Verify this is an action notification
        if notification.notification_type != UnifiedNotificationType.ACTION_REQUIRED:
            raise HTTPException(status_code=400, detail="This notification does not require approval")
        
        # Check if already processed
        if notification.action_status != ActionStatus.PENDING:
            raise HTTPException(status_code=400, detail="Action has already been processed")
        
        # Check if expired
        if notification.is_expired():
            raise HTTPException(status_code=400, detail="Action has expired")
        
        # Process approval/rejection
        if approval_request.approved:
            # Approve action
            notification.approve_action(user.user_id)
            
            # Execute the action
            try:
                execution_result = await action_execution_service.execute_action_from_notification(notification)
                notification.mark_action_completed(execution_result)
                logger.info(f"Action {notification_id} executed successfully for user {user.user_id}")
            except Exception as execution_error:
                notification.mark_action_failed(str(execution_error))
                logger.error(f"Action {notification_id} execution failed: {str(execution_error)}")
        else:
            # Reject action
            notification.reject_action(user.user_id, approval_request.rejection_reason)
            logger.info(f"Action {notification_id} rejected by user {user.user_id}")
        
        # Update notification in database
        update_data = notification.dict()
        await db.unified_notifications.update_one(
            {"notification_id": notification_id},
            {"$set": update_data}
        )
        
        # Create follow-up notification about the outcome
        follow_up_title = f"Action {'Approved' if approval_request.approved else 'Rejected'}"
        if approval_request.approved:
            if notification.action_status == ActionStatus.COMPLETED:
                follow_up_message = f"Your {notification.action_type.value} action has been completed successfully."
                follow_up_type = UnifiedNotificationType.ACTION_COMPLETED
            else:
                follow_up_message = f"Your {notification.action_type.value} action failed to execute: {notification.execution_error}"
                follow_up_type = UnifiedNotificationType.ACTION_FAILED
        else:
            follow_up_message = f"Your {notification.action_type.value} action has been rejected."
            if approval_request.rejection_reason:
                follow_up_message += f" Reason: {approval_request.rejection_reason}"
            follow_up_type = UnifiedNotificationType.ACTION_REJECTED
        
        # Create follow-up notification
        follow_up_notification = UnifiedNotification(
            owner_id=user.user_id,
            title=follow_up_title,
            message=follow_up_message,
            notification_type=follow_up_type,
            priority=NotificationPriority.NORMAL,
            parent_notification_id=notification_id,
            related_action_id=notification_id,
            icon="check" if approval_request.approved else "close",
            color="green" if approval_request.approved and notification.action_status == ActionStatus.COMPLETED else "red"
        )
        
        # Save follow-up notification
        await db.unified_notifications.insert_one(follow_up_notification.dict())
        
        return {
            "message": f"Action {'approved' if approval_request.approved else 'rejected'} successfully",
            "notification": notification,
            "execution_result": notification.execution_result if approval_request.approved else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to process action approval: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to process action approval")


@router.post("/{notification_id}/dismiss")
async def dismiss_notification(
    notification_id: str,
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Dismiss a notification
    """
    try:
        # Update notification status
        result = await db.unified_notifications.update_one(
            {
                "notification_id": notification_id,
                "owner_id": user.user_id
            },
            {
                "$set": {
                    "status": NotificationStatus.DISMISSED.value,
                    "dismissed_at": datetime.now()
                }
            }
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Notification not found")
        
        return {"message": "Notification dismissed successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to dismiss notification: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to dismiss notification")


@router.post("/{notification_id}/mark-read")
async def mark_notification_read(
    notification_id: str,
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Mark a notification as read
    """
    try:
        # Update notification status
        result = await db.unified_notifications.update_one(
            {
                "notification_id": notification_id,
                "owner_id": user.user_id,
                "status": NotificationStatus.UNREAD.value
            },
            {
                "$set": {
                    "status": NotificationStatus.READ.value,
                    "read_at": datetime.now()
                },
                "$inc": {"view_count": 1}
            }
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Notification not found or already read")
        
        return {"message": "Notification marked as read"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to mark notification as read: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to mark notification as read")


@router.post("/mark-all-read")
async def mark_all_notifications_read(
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Mark all unread notifications as read
    """
    try:
        result = await db.unified_notifications.update_many(
            {
                "owner_id": user.user_id,
                "status": NotificationStatus.UNREAD.value
            },
            {
                "$set": {
                    "status": NotificationStatus.READ.value,
                    "read_at": datetime.now()
                }
            }
        )
        
        return {
            "message": "All notifications marked as read",
            "updated_count": result.modified_count
        }
        
    except Exception as e:
        logger.error(f"Failed to mark all notifications as read: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to mark all notifications as read")


@router.get("/stats/dashboard")
async def get_notification_stats(
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Get notification statistics for dashboard
    """
    try:
        # Get current time boundaries
        now = datetime.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=now.weekday())
        month_start = today_start.replace(day=1)
        
        # Total notifications
        total_notifications = await db.unified_notifications.count_documents({"owner_id": user.user_id})
        
        # Unread count
        unread_count = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "status": NotificationStatus.UNREAD.value
        })
        
        # Pending actions count
        pending_actions_count = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "notification_type": UnifiedNotificationType.ACTION_REQUIRED.value,
            "action_status": ActionStatus.PENDING.value,
            "expires_at": {"$gte": now}
        })
        
        # Completed actions count
        completed_actions_count = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "action_status": ActionStatus.COMPLETED.value
        })
        
        # Rejected actions count
        rejected_actions_count = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "action_status": ActionStatus.REJECTED.value
        })
        
        # Reports count
        reports_count = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "notification_type": {"$in": [
                UnifiedNotificationType.REPORT_GENERATED.value,
                UnifiedNotificationType.REPORT_READY.value
            ]}
        })
        
        # Time-based counts
        today_count = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "created_at": {"$gte": today_start}
        })
        
        this_week_count = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "created_at": {"$gte": week_start}
        })
        
        this_month_count = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "created_at": {"$gte": month_start}
        })
        
        # Type distribution
        type_pipeline = [
            {"$match": {"owner_id": user.user_id}},
            {"$group": {"_id": "$notification_type", "count": {"$sum": 1}}}
        ]
        type_distribution_data = await db.unified_notifications.aggregate(type_pipeline).to_list(length=None)
        type_distribution = {item["_id"]: item["count"] for item in type_distribution_data}
        
        # Priority distribution
        priority_pipeline = [
            {"$match": {"owner_id": user.user_id}},
            {"$group": {"_id": "$priority", "count": {"$sum": 1}}}
        ]
        priority_distribution_data = await db.unified_notifications.aggregate(priority_pipeline).to_list(length=None)
        priority_distribution = {item["_id"]: item["count"] for item in priority_distribution_data}
        
        # Action status distribution
        action_status_pipeline = [
            {"$match": {"owner_id": user.user_id, "action_status": {"$exists": True}}},
            {"$group": {"_id": "$action_status", "count": {"$sum": 1}}}
        ]
        action_status_distribution_data = await db.unified_notifications.aggregate(action_status_pipeline).to_list(length=None)
        action_status_distribution = {item["_id"]: item["count"] for item in action_status_distribution_data}
        
        # Recent activity (last 10 interactions)
        recent_activity_pipeline = [
            {"$match": {"owner_id": user.user_id}},
            {"$sort": {"created_at": -1}},
            {"$limit": 10},
            {"$project": {
                "notification_id": 1,
                "title": 1,
                "notification_type": 1,
                "status": 1,
                "action_status": 1,
                "created_at": 1,
                "acted_at": 1
            }}
        ]
        recent_activity_data = await db.unified_notifications.aggregate(recent_activity_pipeline).to_list(length=10)
        recent_activity = [
            {
                "notification_id": item["notification_id"],
                "title": item["title"],
                "type": item["notification_type"],
                "status": item.get("status"),
                "action_status": item.get("action_status"),
                "created_at": item["created_at"],
                "acted_at": item.get("acted_at")
            }
            for item in recent_activity_data
        ]
        
        # Calculate engagement metrics
        # Average response time for actions
        response_time_pipeline = [
            {"$match": {
                "owner_id": user.user_id,
                "acted_at": {"$exists": True},
                "created_at": {"$exists": True}
            }},
            {"$project": {
                "response_time": {"$subtract": ["$acted_at", "$created_at"]}
            }},
            {"$group": {
                "_id": None,
                "avg_response_time": {"$avg": "$response_time"}
            }}
        ]
        response_time_data = await db.unified_notifications.aggregate(response_time_pipeline).to_list(length=1)
        avg_response_time_ms = response_time_data[0]["avg_response_time"] if response_time_data else 0
        avg_response_time_minutes = avg_response_time_ms / (1000 * 60) if avg_response_time_ms else 0
        
        # Approval rate
        total_actions = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "notification_type": UnifiedNotificationType.ACTION_REQUIRED.value
        })
        approved_actions = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "action_status": ActionStatus.APPROVED.value
        })
        approval_rate = (approved_actions / total_actions) if total_actions > 0 else 0
        
        # Interaction rate (read + acted upon)
        interacted_notifications = await db.unified_notifications.count_documents({
            "owner_id": user.user_id,
            "status": {"$in": [NotificationStatus.READ.value, NotificationStatus.ACTED_UPON.value]}
        })
        interaction_rate = (interacted_notifications / total_notifications) if total_notifications > 0 else 0
        
        return NotificationStatsResponse(
            total_notifications=total_notifications,
            unread_count=unread_count,
            pending_actions_count=pending_actions_count,
            completed_actions_count=completed_actions_count,
            rejected_actions_count=rejected_actions_count,
            reports_count=reports_count,
            today_count=today_count,
            this_week_count=this_week_count,
            this_month_count=this_month_count,
            type_distribution=type_distribution,
            priority_distribution=priority_distribution,
            action_status_distribution=action_status_distribution,
            recent_activity=recent_activity,
            avg_response_time_minutes=avg_response_time_minutes,
            approval_rate=approval_rate,
            interaction_rate=interaction_rate
        )
        
    except Exception as e:
        logger.error(f"Failed to get notification stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve notification statistics")


@router.post("/")
async def create_unified_notification(
    notification_request: CreateUnifiedNotificationRequest,
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Create a new unified notification (for testing/admin use)
    """
    try:
        # Verify admin role for manual notification creation
        if user.role not in [UserRole.ADMIN, UserRole.OWNER]:
            raise HTTPException(status_code=403, detail="Admin access required")
        
        # Create notification based on type
        if notification_request.notification_type == UnifiedNotificationType.ACTION_REQUIRED:
            if not notification_request.action_type or not notification_request.action_data:
                raise HTTPException(status_code=400, detail="Action type and data required for action notifications")
            
            notification = create_action_notification(
                owner_id=user.user_id,
                action_type=notification_request.action_type,
                action_data=notification_request.action_data,
                title=notification_request.title,
                message=notification_request.message,
                ai_suggestion=notification_request.ai_reasoning,
                expires_hours=notification_request.expires_after_hours or 1
            )
            
        elif notification_request.notification_type in [UnifiedNotificationType.REPORT_GENERATED, UnifiedNotificationType.REPORT_READY]:
            if not notification_request.report_id:
                raise HTTPException(status_code=400, detail="Report ID required for report notifications")
            
            notification = create_report_notification(
                owner_id=user.user_id,
                report_id=notification_request.report_id,
                report_type=notification_request.report_type or "custom",
                title=notification_request.title,
                message=notification_request.message,
                report_data=notification_request.report_data
            )
            
        else:
            # Regular notification
            notification = create_business_alert_notification(
                owner_id=user.user_id,
                title=notification_request.title,
                message=notification_request.message,
                priority=notification_request.priority
            )
            notification.notification_type = notification_request.notification_type
            notification.detailed_content = notification_request.detailed_content
            notification.summary = notification_request.summary
            notification.icon = notification_request.icon
            notification.color = notification_request.color
            notification.emoji = notification_request.emoji
        
        # Set common fields
        notification.related_conversation_id = notification_request.related_conversation_id
        notification.related_session_id = notification_request.related_session_id
        notification.ai_reasoning = notification_request.ai_reasoning
        notification.send_push = notification_request.send_push
        
        if notification_request.schedule_for:
            notification.scheduled_for = notification_request.schedule_for
        
        # Save to database
        await db.unified_notifications.insert_one(notification.dict())
        
        return {
            "message": "Notification created successfully",
            "notification_id": notification.notification_id,
            "notification": notification
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create notification: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create notification")


@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: str,
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Delete a notification (admin only)
    """
    try:
        # Verify admin role
        if user.role != UserRole.ADMIN:
            raise HTTPException(status_code=403, detail="Admin access required")
        
        result = await db.unified_notifications.delete_one({
            "notification_id": notification_id,
            "owner_id": user.user_id
        })
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Notification not found")
        
        return {"message": "Notification deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete notification: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete notification")