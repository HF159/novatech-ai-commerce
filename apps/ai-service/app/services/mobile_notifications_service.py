"""
Mobile Notifications Service

Handles push notifications and in-app notifications for the Flutter mobile app,
specifically for AI action approvals and business reports.
"""

import logging
import json
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

from app.models.ai_actions import (
    AIAction, ActionNotification, ActionType, ActionStatus
)
from app.models.notifications import (
    MobileNotification, NotificationType, NotificationPriority
)
from app.database.mongodb import get_mongodb
from app.config.settings_simple import settings

logger = logging.getLogger(__name__)


class MobileNotificationsService:
    """
    Service for handling mobile app notifications
    """
    
    def __init__(self):
        self.push_service_url = getattr(settings, 'PUSH_NOTIFICATION_URL', None)
        self.push_service_key = getattr(settings, 'PUSH_NOTIFICATION_KEY', None)
        
    async def send_action_approval_notification(
        self, 
        action: AIAction
    ) -> Dict[str, Any]:
        """
        Send notification to mobile app for action approval
        """
        try:
            # Create notification content based on action type
            notification_content = await self._create_action_notification_content(action)
            
            # Create mobile notification
            mobile_notification = MobileNotification(
                user_id=action.owner_id,
                notification_type=NotificationType.ACTION_APPROVAL,
                title=notification_content["title"],
                message=notification_content["message"],
                data=notification_content["data"],
                priority=self._determine_notification_priority(action),
                action_required=True,
                expires_at=action.expires_at
            )
            
            # Save to database
            await self._save_notification(mobile_notification)
            
            # Send push notification
            push_result = await self._send_push_notification(mobile_notification)
            
            # Send in-app notification via WebSocket if connected
            websocket_result = await self._send_websocket_notification(mobile_notification)
            
            return {
                "success": True,
                "notification_id": mobile_notification.notification_id,
                "push_sent": push_result["success"],
                "websocket_sent": websocket_result["success"],
                "expires_at": action.expires_at
            }
            
        except Exception as e:
            logger.error(f"Failed to send action approval notification: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def send_action_completion_notification(
        self,
        action: AIAction,
        execution_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Send notification about action completion
        """
        try:
            # Create completion notification content
            success = execution_result.get("success", False)
            
            if success:
                title = f"✅ Action Completed: {action.action_type.value.replace('_', ' ').title()}"
                message = execution_result.get("message", "Your action has been completed successfully.")
            else:
                title = f"❌ Action Failed: {action.action_type.value.replace('_', ' ').title()}"
                message = f"Action failed: {execution_result.get('error', 'Unknown error')}"
            
            mobile_notification = MobileNotification(
                user_id=action.owner_id,
                notification_type=NotificationType.ACTION_COMPLETION,
                title=title,
                message=message,
                data={
                    "action_id": action.action_id,
                    "action_type": action.action_type.value,
                    "success": success,
                    "execution_result": execution_result
                },
                priority=NotificationPriority.NORMAL,
                action_required=False
            )
            
            # Save and send
            await self._save_notification(mobile_notification)
            push_result = await self._send_push_notification(mobile_notification)
            websocket_result = await self._send_websocket_notification(mobile_notification)
            
            return {
                "success": True,
                "notification_id": mobile_notification.notification_id,
                "push_sent": push_result["success"],
                "websocket_sent": websocket_result["success"]
            }
            
        except Exception as e:
            logger.error(f"Failed to send completion notification: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def send_report_notification(
        self,
        owner_id: str,
        report_title: str,
        report_id: str,
        report_summary: str
    ) -> Dict[str, Any]:
        """
        Send notification about new report
        """
        try:
            mobile_notification = MobileNotification(
                user_id=owner_id,
                notification_type=NotificationType.REPORT_READY,
                title=f"📊 Report Ready: {report_title}",
                message=f"Your requested report is ready: {report_summary[:100]}...",
                data={
                    "report_id": report_id,
                    "report_title": report_title,
                    "report_summary": report_summary
                },
                priority=NotificationPriority.NORMAL,
                action_required=False
            )
            
            await self._save_notification(mobile_notification)
            push_result = await self._send_push_notification(mobile_notification)
            websocket_result = await self._send_websocket_notification(mobile_notification)
            
            return {
                "success": True,
                "notification_id": mobile_notification.notification_id,
                "push_sent": push_result["success"],
                "websocket_sent": websocket_result["success"]
            }
            
        except Exception as e:
            logger.error(f"Failed to send report notification: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def send_custom_notification(
        self,
        owner_id: str,
        title: str,
        message: str,
        data: Optional[Dict[str, Any]] = None,
        priority: NotificationPriority = NotificationPriority.NORMAL
    ) -> Dict[str, Any]:
        """
        Send custom notification to owner
        """
        try:
            mobile_notification = MobileNotification(
                user_id=owner_id,
                notification_type=NotificationType.CUSTOM,
                title=title,
                message=message,
                data=data or {},
                priority=priority,
                action_required=False
            )
            
            await self._save_notification(mobile_notification)
            push_result = await self._send_push_notification(mobile_notification)
            websocket_result = await self._send_websocket_notification(mobile_notification)
            
            return {
                "success": True,
                "notification_id": mobile_notification.notification_id,
                "push_sent": push_result["success"],
                "websocket_sent": websocket_result["success"]
            }
            
        except Exception as e:
            logger.error(f"Failed to send custom notification: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def get_user_notifications(
        self,
        user_id: str,
        limit: int = 50,
        offset: int = 0,
        unread_only: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Get notifications for user (for mobile app)
        """
        try:
            db = await get_mongodb()
            
            query = {"user_id": user_id}
            if unread_only:
                query["read_at"] = None
            
            notifications = await db.mobile_notifications.find(query).sort("created_at", -1).skip(offset).limit(limit).to_list(length=limit)
            
            # Format for mobile app
            formatted_notifications = []
            for notification in notifications:
                formatted_notification = {
                    "notification_id": notification["notification_id"],
                    "type": notification["notification_type"],
                    "title": notification["title"],
                    "message": notification["message"],
                    "data": notification["data"],
                    "priority": notification["priority"],
                    "action_required": notification["action_required"],
                    "created_at": notification["created_at"],
                    "read_at": notification.get("read_at"),
                    "expires_at": notification.get("expires_at"),
                    "is_expired": notification.get("expires_at") and notification["expires_at"] < datetime.now() if notification.get("expires_at") else False
                }
                formatted_notifications.append(formatted_notification)
            
            return formatted_notifications
            
        except Exception as e:
            logger.error(f"Failed to get user notifications: {str(e)}")
            return []
    
    async def mark_notification_read(
        self,
        notification_id: str,
        user_id: str
    ) -> bool:
        """
        Mark notification as read
        """
        try:
            db = await get_mongodb()
            
            result = await db.mobile_notifications.update_one(
                {"notification_id": notification_id, "user_id": user_id},
                {"$set": {"read_at": datetime.now()}}
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"Failed to mark notification as read: {str(e)}")
            return False
    
    async def get_unread_count(self, user_id: str) -> int:
        """
        Get count of unread notifications
        """
        try:
            db = await get_mongodb()
            
            count = await db.mobile_notifications.count_documents({
                "user_id": user_id,
                "read_at": None,
                "$or": [
                    {"expires_at": None},
                    {"expires_at": {"$gte": datetime.now()}}
                ]
            })
            
            return count
            
        except Exception as e:
            logger.error(f"Failed to get unread count: {str(e)}")
            return 0
    
    async def send_action_reminder(self, action: AIAction) -> Dict[str, Any]:
        """
        Send reminder for pending action (30 minutes before expiry)
        """
        try:
            time_left = action.expires_at - datetime.now()
            minutes_left = int(time_left.total_seconds() / 60)
            
            mobile_notification = MobileNotification(
                user_id=action.owner_id,
                notification_type=NotificationType.ACTION_REMINDER,
                title=f"⏰ Action Reminder: {action.action_type.value.replace('_', ' ').title()}",
                message=f"Your action approval expires in {minutes_left} minutes. Please review and approve.",
                data={
                    "action_id": action.action_id,
                    "action_type": action.action_type.value,
                    "expires_at": action.expires_at.isoformat(),
                    "minutes_left": minutes_left
                },
                priority=NotificationPriority.HIGH,
                action_required=True
            )
            
            await self._save_notification(mobile_notification)
            push_result = await self._send_push_notification(mobile_notification)
            websocket_result = await self._send_websocket_notification(mobile_notification)
            
            # Mark action as reminder sent
            db = await get_mongodb()
            await db.ai_actions.update_one(
                {"action_id": action.action_id},
                {"$set": {"reminder_sent": True}}
            )
            
            return {
                "success": True,
                "notification_id": mobile_notification.notification_id,
                "push_sent": push_result["success"],
                "websocket_sent": websocket_result["success"]
            }
            
        except Exception as e:
            logger.error(f"Failed to send action reminder: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _create_action_notification_content(self, action: AIAction) -> Dict[str, Any]:
        """
        Create notification content based on action type
        """
        action_titles = {
            ActionType.CREATE_COUPON: "🎫 Coupon Creation",
            ActionType.SEND_EMAIL: "📧 Email Campaign", 
            ActionType.GENERATE_REPORT: "📊 Report Generation",
            ActionType.CHAINED_ACTION: "🔗 Multiple Actions"
        }
        
        title = f"Approval Required: {action_titles.get(action.action_type, action.action_type.value)}"
        
        # Create specific message based on action type
        if action.action_type == ActionType.CREATE_COUPON:
            coupon_params = action.action_data.parameters
            message = f"AI wants to create a {coupon_params.discount_value}% discount coupon. Tap to review and approve."
        
        elif action.action_type == ActionType.SEND_EMAIL:
            email_data = action.action_data
            target_type = email_data.targeting.target_type.value.replace('_', ' ')
            message = f"AI wants to send email campaign to {target_type}. Tap to review and approve."
        
        elif action.action_type == ActionType.GENERATE_REPORT:
            report_params = action.action_data.parameters
            report_type = report_params.report_type.value.replace('_', ' ')
            message = f"AI wants to generate a {report_type} report. Tap to review and approve."
        
        elif action.action_type == ActionType.CHAINED_ACTION:
            chained_data = action.action_data
            num_actions = len(chained_data.actions)
            message = f"AI wants to execute {num_actions} actions together. Tap to review and approve."
        
        else:
            message = "AI has prepared an action for your approval. Tap to review."
        
        # Add AI reasoning if available
        if action.ai_suggestion:
            message += f"\n\nAI reasoning: {action.ai_suggestion[:100]}..."
        
        data = {
            "action_id": action.action_id,
            "action_type": action.action_type.value,
            "expires_at": action.expires_at.isoformat(),
            "conversation_id": action.conversation_id,
            "owner_request": action.owner_request,
            "ai_suggestion": action.ai_suggestion,
            "detected_mood": action.detected_mood.value if action.detected_mood else None,
            "priority": action.priority.value
        }
        
        return {
            "title": title,
            "message": message,
            "data": data
        }
    
    def _determine_notification_priority(self, action: AIAction) -> NotificationPriority:
        """
        Determine notification priority based on action
        """
        if action.priority.value == "urgent":
            return NotificationPriority.HIGH
        elif action.priority.value == "high":
            return NotificationPriority.HIGH
        elif action.priority.value == "medium":
            return NotificationPriority.MEDIUM
        else:
            return NotificationPriority.LOW
    
    async def _save_notification(self, notification: MobileNotification) -> bool:
        """
        Save notification to database
        """
        try:
            db = await get_mongodb()
            await db.mobile_notifications.insert_one(notification.dict())
            return True
        except Exception as e:
            logger.error(f"Failed to save notification: {str(e)}")
            return False
    
    async def _send_push_notification(self, notification: MobileNotification) -> Dict[str, Any]:
        """
        Send push notification to mobile device
        """
        try:
            # This would integrate with actual push notification service
            # For now, we'll simulate the process
            
            if not self.push_service_url or not self.push_service_key:
                logger.warning("Push notification service not configured")
                return {"success": False, "error": "Push service not configured"}
            
            # Prepare push notification payload
            push_payload = {
                "user_id": notification.user_id,
                "title": notification.title,
                "message": notification.message,
                "data": notification.data,
                "priority": notification.priority.value,
                "notification_id": notification.notification_id
            }
            
            # Here you would call the actual push notification service
            # For example: Firebase Cloud Messaging, Apple Push Notification service, etc.
            # 
            # Example pseudo-code:
            # response = await http_client.post(
            #     self.push_service_url,
            #     headers={"Authorization": f"Bearer {self.push_service_key}"},
            #     json=push_payload
            # )
            # 
            # return {
            #     "success": response.status_code == 200,
            #     "push_id": response.json().get("push_id"),
            #     "message": "Push notification sent"
            # }
            
            # Simulate successful push for now
            logger.info(f"Would send push notification: {notification.title}")
            return {
                "success": True,
                "push_id": f"push_{notification.notification_id}",
                "message": "Push notification sent (simulated)"
            }
            
        except Exception as e:
            logger.error(f"Failed to send push notification: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _send_websocket_notification(self, notification: MobileNotification) -> Dict[str, Any]:
        """
        Send real-time notification via WebSocket if user is connected
        """
        try:
            # This would integrate with your WebSocket manager
            # to send real-time notifications to connected mobile apps
            
            from app.core.websocket_manager import websocket_manager
            
            # Check if user has active WebSocket connection
            connections = websocket_manager.get_user_connections(notification.user_id)
            
            if connections:
                # Send to all user's connections
                notification_message = {
                    "type": "notification",
                    "notification_id": notification.notification_id,
                    "notification_type": notification.notification_type.value,
                    "title": notification.title,
                    "message": notification.message,
                    "data": notification.data,
                    "priority": notification.priority.value,
                    "action_required": notification.action_required,
                    "created_at": notification.created_at.isoformat()
                }
                
                sent_count = 0
                for connection in connections:
                    try:
                        await connection.send_text(json.dumps(notification_message))
                        sent_count += 1
                    except Exception as e:
                        logger.warning(f"Failed to send WebSocket notification to connection: {str(e)}")
                
                return {
                    "success": sent_count > 0,
                    "connections_notified": sent_count,
                    "message": f"Sent to {sent_count} WebSocket connections"
                }
            else:
                return {
                    "success": False,
                    "message": "No active WebSocket connections"
                }
                
        except Exception as e:
            logger.error(f"Failed to send WebSocket notification: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def cleanup_expired_notifications(self, days_old: int = 30) -> int:
        """
        Clean up old expired notifications
        """
        try:
            db = await get_mongodb()
            
            cutoff_date = datetime.now() - timedelta(days=days_old)
            
            result = await db.mobile_notifications.delete_many({
                "$or": [
                    {"created_at": {"$lt": cutoff_date}},
                    {"expires_at": {"$lt": datetime.now()}}
                ]
            })
            
            logger.info(f"Cleaned up {result.deleted_count} expired notifications")
            return result.deleted_count
            
        except Exception as e:
            logger.error(f"Failed to cleanup expired notifications: {str(e)}")
            return 0


# Global instance
mobile_notifications_service = MobileNotificationsService()