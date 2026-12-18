"""
Business Hours Integration Service

Implements intelligent business hours management for notifications,
alerts, and time-aware business operations with owner preferences.
"""

import json
import logging
from datetime import datetime, timedelta, time as dt_time
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
from dataclasses import dataclass
import pytz

from app.services.advanced_memory_service import AdvancedBusinessMemoryManager
from app.models.advanced_memory import DaySchedule, BusinessHours

logger = logging.getLogger(__name__)


class NotificationPriority(str, Enum):
    """Notification priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"
    CRITICAL = "critical"


class NotificationType(str, Enum):
    """Types of business notifications"""
    SALES_ALERT = "sales_alert"
    INVENTORY_ALERT = "inventory_alert"
    CUSTOMER_ALERT = "customer_alert"
    ORDER_ALERT = "order_alert"
    SYSTEM_ALERT = "system_alert"
    PERFORMANCE_REPORT = "performance_report"
    DAILY_SUMMARY = "daily_summary"
    WEEKLY_SUMMARY = "weekly_summary"
    CUSTOM_REMINDER = "custom_reminder"


@dataclass
class NotificationRequest:
    """Represents a notification request"""
    type: NotificationType
    priority: NotificationPriority
    title: str
    message: str
    data: Dict[str, Any]
    requested_at: datetime
    preferred_delivery_time: Optional[datetime] = None
    max_delay_hours: int = 24
    user_id: str = ""


@dataclass
class NotificationSchedule:
    """Scheduled notification with delivery details"""
    request: NotificationRequest
    scheduled_delivery: datetime
    delivery_method: str
    retry_count: int = 0
    max_retries: int = 3


class BusinessHoursService:
    """Service for business hours management and intelligent notifications"""
    
    def __init__(self):
        self.memory_manager = AdvancedBusinessMemoryManager()
        
        # Default timezone - should be configurable per user
        self.default_timezone = pytz.timezone('UTC')
        
        # Notification priority rules
        self.priority_rules = {
            NotificationPriority.CRITICAL: {
                "immediate": True,
                "ignore_business_hours": True,
                "max_delay_minutes": 0
            },
            NotificationPriority.URGENT: {
                "immediate": True,
                "ignore_business_hours": False,
                "max_delay_minutes": 30
            },
            NotificationPriority.HIGH: {
                "immediate": False,
                "ignore_business_hours": False,
                "max_delay_minutes": 120
            },
            NotificationPriority.MEDIUM: {
                "immediate": False,
                "ignore_business_hours": False,
                "max_delay_minutes": 480
            },
            NotificationPriority.LOW: {
                "immediate": False,
                "ignore_business_hours": False,
                "max_delay_minutes": 1440  # 24 hours
            }
        }
    
    async def is_business_hours(self, user_id: str, check_time: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Check if the given time falls within business hours
        
        Args:
            user_id: Business owner ID
            check_time: Time to check (defaults to now)
            
        Returns:
            Dictionary with business hours status and details
        """
        try:
            if check_time is None:
                check_time = datetime.now()
            
            # Get user's business hours
            context = await self.memory_manager.get_context_for_ai(user_id)
            business_hours = context.business_hours
            
            # Get the day of week (0=Monday, 6=Sunday)
            weekday = check_time.weekday()
            
            # Map weekday to business hours
            day_mapping = {
                0: business_hours.monday,
                1: business_hours.tuesday,
                2: business_hours.wednesday,
                3: business_hours.thursday,
                4: business_hours.friday,
                5: business_hours.saturday,
                6: business_hours.sunday
            }
            
            day_schedule = day_mapping.get(weekday)
            
            if not day_schedule or day_schedule.closed:
                return {
                    "is_business_hours": False,
                    "day": check_time.strftime("%A"),
                    "status": "closed",
                    "next_business_time": await self._get_next_business_time(user_id, check_time),
                    "current_time": check_time.isoformat()
                }
            
            # Check if current time is within business hours
            current_time = check_time.time()
            start_time = dt_time.fromisoformat(day_schedule.start)
            end_time = dt_time.fromisoformat(day_schedule.end)
            
            is_open = start_time <= current_time <= end_time
            
            return {
                "is_business_hours": is_open,
                "day": check_time.strftime("%A"),
                "status": "open" if is_open else "closed",
                "business_start": day_schedule.start,
                "business_end": day_schedule.end,
                "current_time": check_time.isoformat(),
                "next_business_time": await self._get_next_business_time(user_id, check_time) if not is_open else None,
                "minutes_until_close": self._minutes_until_close(current_time, end_time) if is_open else None
            }
            
        except Exception as e:
            logger.error(f"Failed to check business hours for {user_id}: {str(e)}")
            return {
                "is_business_hours": False,
                "status": "error",
                "error": str(e)
            }
    
    async def schedule_notification(
        self, 
        user_id: str, 
        notification: NotificationRequest
    ) -> Dict[str, Any]:
        """
        Schedule a notification based on business hours and priority
        
        Args:
            user_id: Business owner ID
            notification: Notification request details
            
        Returns:
            Scheduled notification details
        """
        try:
            notification.user_id = user_id
            
            # Get priority rules
            priority_rule = self.priority_rules.get(
                notification.priority, 
                self.priority_rules[NotificationPriority.MEDIUM]
            )
            
            # Check if notification should be sent immediately
            if priority_rule["immediate"] or priority_rule["ignore_business_hours"]:
                scheduled_delivery = datetime.now()
                delivery_method = "immediate"
            else:
                # Schedule based on business hours
                scheduled_delivery = await self._calculate_optimal_delivery_time(
                    user_id, 
                    notification, 
                    priority_rule
                )
                delivery_method = "scheduled"
            
            # Create notification schedule
            schedule = NotificationSchedule(
                request=notification,
                scheduled_delivery=scheduled_delivery,
                delivery_method=delivery_method
            )
            
            # Store in memory system
            await self._store_notification_schedule(user_id, schedule)
            
            return {
                "notification_id": f"{user_id}_{notification.requested_at.timestamp()}",
                "scheduled_delivery": scheduled_delivery.isoformat(),
                "delivery_method": delivery_method,
                "priority": notification.priority.value,
                "estimated_delay_minutes": (scheduled_delivery - notification.requested_at).total_seconds() / 60,
                "business_hours_respected": not priority_rule["ignore_business_hours"]
            }
            
        except Exception as e:
            logger.error(f"Failed to schedule notification for {user_id}: {str(e)}")
            return {
                "notification_id": None,
                "error": str(e),
                "scheduled_delivery": None
            }
    
    async def _calculate_optimal_delivery_time(
        self, 
        user_id: str, 
        notification: NotificationRequest, 
        priority_rule: Dict[str, Any]
    ) -> datetime:
        """Calculate optimal delivery time based on business hours and preferences"""
        try:
            now = datetime.now()
            
            # If user specified preferred delivery time, try to honor it
            if notification.preferred_delivery_time:
                preferred_time = notification.preferred_delivery_time
                business_status = await self.is_business_hours(user_id, preferred_time)
                
                if business_status["is_business_hours"]:
                    return preferred_time
            
            # Check if we're currently in business hours
            current_status = await self.is_business_hours(user_id, now)
            
            if current_status["is_business_hours"]:
                # We're in business hours, schedule based on priority
                max_delay_minutes = priority_rule["max_delay_minutes"]
                
                # For immediate priorities, send now
                if max_delay_minutes <= 30:
                    return now
                
                # For others, schedule within business hours but with some delay
                delay_minutes = min(max_delay_minutes, 60)  # Cap at 1 hour during business hours
                return now + timedelta(minutes=delay_minutes)
            else:
                # We're outside business hours, schedule for next business day
                next_business_time = current_status.get("next_business_time")
                if next_business_time:
                    next_time = datetime.fromisoformat(next_business_time)
                    
                    # Add some buffer time after business hours start
                    buffer_minutes = 30 if notification.priority in [NotificationPriority.HIGH, NotificationPriority.URGENT] else 60
                    return next_time + timedelta(minutes=buffer_minutes)
                else:
                    # Fallback: schedule for tomorrow at 9 AM
                    tomorrow = now + timedelta(days=1)
                    return tomorrow.replace(hour=9, minute=0, second=0, microsecond=0)
            
        except Exception as e:
            logger.error(f"Failed to calculate optimal delivery time: {str(e)}")
            # Fallback to immediate delivery
            return datetime.now()
    
    async def _get_next_business_time(self, user_id: str, from_time: datetime) -> Optional[str]:
        """Get the next time the business will be open"""
        try:
            context = await self.memory_manager.get_context_for_ai(user_id)
            business_hours = context.business_hours
            
            # Check next 7 days
            for days_ahead in range(1, 8):
                check_date = from_time + timedelta(days=days_ahead)
                weekday = check_date.weekday()
                
                # Map weekday to business hours
                day_mapping = {
                    0: business_hours.monday,
                    1: business_hours.tuesday,
                    2: business_hours.wednesday,
                    3: business_hours.thursday,
                    4: business_hours.friday,
                    5: business_hours.saturday,
                    6: business_hours.sunday
                }
                
                day_schedule = day_mapping.get(weekday)
                
                if day_schedule and not day_schedule.closed:
                    # Found next business day
                    next_business_datetime = check_date.replace(
                        hour=int(day_schedule.start.split(':')[0]),
                        minute=int(day_schedule.start.split(':')[1]),
                        second=0,
                        microsecond=0
                    )
                    return next_business_datetime.isoformat()
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get next business time: {str(e)}")
            return None
    
    def _minutes_until_close(self, current_time: dt_time, end_time: dt_time) -> int:
        """Calculate minutes until business closes"""
        try:
            current_datetime = datetime.combine(datetime.today(), current_time)
            end_datetime = datetime.combine(datetime.today(), end_time)
            
            if end_datetime < current_datetime:
                # Business closes tomorrow
                end_datetime += timedelta(days=1)
            
            delta = end_datetime - current_datetime
            return int(delta.total_seconds() / 60)
            
        except Exception as e:
            logger.error(f"Failed to calculate minutes until close: {str(e)}")
            return 0
    
    async def _store_notification_schedule(self, user_id: str, schedule: NotificationSchedule):
        """Store notification schedule in memory system"""
        try:
            notification_data = {
                "timestamp": datetime.now().isoformat(),
                "role": "system",
                "content": f"Notification scheduled: {schedule.request.title}",
                "intent": "notification_scheduling",
                "notification_type": schedule.request.type.value,
                "priority": schedule.request.priority.value,
                "scheduled_delivery": schedule.scheduled_delivery.isoformat(),
                "delivery_method": schedule.delivery_method
            }
            
            await self.memory_manager.handle_message_interaction(user_id, notification_data)
            
        except Exception as e:
            logger.error(f"Failed to store notification schedule: {str(e)}")
    
    async def get_pending_notifications(self, user_id: str) -> List[Dict[str, Any]]:
        """Get pending notifications for the user"""
        try:
            # This would typically query a notification queue database
            # For now, we'll return notifications from memory
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            # Extract notification data from recent messages
            notifications = []
            for message in context.short_memory.current_conversation[-10:]:
                if hasattr(message, 'intent') and message.intent == "notification_scheduling":
                    notifications.append({
                        "timestamp": message.timestamp,
                        "content": message.content,
                        "notification_type": getattr(message, 'notification_type', 'unknown'),
                        "priority": getattr(message, 'priority', 'medium'),
                        "scheduled_delivery": getattr(message, 'scheduled_delivery', None),
                        "delivery_method": getattr(message, 'delivery_method', 'unknown')
                    })
            
            return notifications
            
        except Exception as e:
            logger.error(f"Failed to get pending notifications: {str(e)}")
            return []
    
    async def update_business_hours(
        self, 
        user_id: str, 
        new_hours: BusinessHours,
        updated_by: str = "owner"
    ) -> Dict[str, Any]:
        """Update business hours for the user"""
        try:
            # Get current context
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            # Update business hours
            new_hours.last_updated = datetime.now()
            new_hours.updated_by = updated_by
            
            # Store update in memory
            update_data = {
                "timestamp": datetime.now().isoformat(),
                "role": "system",
                "content": f"Business hours updated by {updated_by}",
                "intent": "business_hours_update",
                "data_accessed": ["business_hours"]
            }
            
            await self.memory_manager.handle_message_interaction(user_id, update_data)
            
            return {
                "success": True,
                "updated_hours": new_hours.dict(),
                "updated_by": updated_by,
                "timestamp": new_hours.last_updated.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to update business hours: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_business_hours_analytics(self, user_id: str) -> Dict[str, Any]:
        """Get analytics about business hours and notification patterns"""
        try:
            context = await self.memory_manager.get_context_for_ai(user_id)
            business_hours = context.business_hours
            
            # Calculate total business hours per week
            total_hours = 0
            open_days = 0
            
            for day_schedule in [
                business_hours.monday, business_hours.tuesday, business_hours.wednesday,
                business_hours.thursday, business_hours.friday, business_hours.saturday, business_hours.sunday
            ]:
                if not day_schedule.closed:
                    open_days += 1
                    start_time = dt_time.fromisoformat(day_schedule.start)
                    end_time = dt_time.fromisoformat(day_schedule.end)
                    
                    # Calculate hours for this day
                    start_datetime = datetime.combine(datetime.today(), start_time)
                    end_datetime = datetime.combine(datetime.today(), end_time)
                    
                    if end_datetime < start_datetime:
                        end_datetime += timedelta(days=1)
                    
                    day_hours = (end_datetime - start_datetime).total_seconds() / 3600
                    total_hours += day_hours
            
            # Get current business status
            current_status = await self.is_business_hours(user_id)
            
            return {
                "total_weekly_hours": round(total_hours, 2),
                "open_days_per_week": open_days,
                "average_daily_hours": round(total_hours / 7, 2) if total_hours > 0 else 0,
                "current_status": current_status,
                "business_hours": business_hours.dict(),
                "last_updated": business_hours.last_updated.isoformat(),
                "updated_by": business_hours.updated_by
            }
            
        except Exception as e:
            logger.error(f"Failed to get business hours analytics: {str(e)}")
            return {
                "error": str(e)
            }
    
    async def create_business_alert(
        self,
        user_id: str,
        alert_type: NotificationType,
        priority: NotificationPriority,
        title: str,
        message: str,
        data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Create a business alert with intelligent scheduling"""
        try:
            notification = NotificationRequest(
                type=alert_type,
                priority=priority,
                title=title,
                message=message,
                data=data or {},
                requested_at=datetime.now(),
                user_id=user_id
            )
            
            # Schedule the notification
            result = await self.schedule_notification(user_id, notification)
            
            return {
                "alert_created": True,
                "alert_type": alert_type.value,
                "priority": priority.value,
                "scheduling_result": result
            }
            
        except Exception as e:
            logger.error(f"Failed to create business alert: {str(e)}")
            return {
                "alert_created": False,
                "error": str(e)
            }