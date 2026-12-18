"""
Action Timeout Service

Handles timeout and reminder system for AI actions that require owner approval.
Monitors pending actions and sends reminders before expiration.
"""

import logging
import asyncio
from typing import List, Dict, Any
from datetime import datetime, timedelta

from app.models.ai_actions import AIAction, ActionStatus
from app.database.mongodb import get_mongodb
from app.services.mobile_notifications_service import mobile_notifications_service
from app.config.settings_simple import settings

logger = logging.getLogger(__name__)


class ActionTimeoutService:
    """
    Service for managing action timeouts and reminders
    """
    
    def __init__(self):
        self.check_interval = 60  # Check every minute
        self.reminder_before_expiry = 30  # Send reminder 30 minutes before expiry
        self.running = False
        self.task = None
    
    async def start(self):
        """Start the timeout monitoring service"""
        if self.running:
            return
        
        self.running = True
        self.task = asyncio.create_task(self._monitor_actions())
        logger.info("Action timeout service started")
    
    async def stop(self):
        """Stop the timeout monitoring service"""
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        logger.info("Action timeout service stopped")
    
    async def _monitor_actions(self):
        """Main monitoring loop"""
        while self.running:
            try:
                await self._check_pending_actions()
                await self._check_expired_actions()
                await asyncio.sleep(self.check_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in action monitoring loop: {str(e)}")
                await asyncio.sleep(self.check_interval)
    
    async def _check_pending_actions(self):
        """Check pending actions for reminder sending"""
        try:
            db = await get_mongodb()
            
            # Calculate reminder time (30 minutes before expiry)
            reminder_time = datetime.now() + timedelta(minutes=self.reminder_before_expiry)
            
            # Find actions that need reminders
            actions_needing_reminders = await db.ai_actions.find({
                "status": ActionStatus.PENDING.value,
                "reminder_sent": {"$ne": True},
                "expires_at": {
                    "$gte": datetime.now(),  # Not yet expired
                    "$lte": reminder_time    # Expires within reminder window
                }
            }).to_list(length=None)
            
            for action_data in actions_needing_reminders:
                try:
                    action = AIAction(**action_data)
                    await self._send_action_reminder(action)
                except Exception as e:
                    logger.error(f"Failed to send reminder for action {action_data.get('action_id')}: {str(e)}")
            
            if actions_needing_reminders:
                logger.info(f"Sent reminders for {len(actions_needing_reminders)} actions")
                
        except Exception as e:
            logger.error(f"Failed to check pending actions: {str(e)}")
    
    async def _check_expired_actions(self):
        """Check and mark expired actions"""
        try:
            db = await get_mongodb()
            
            # Find expired actions
            expired_actions = await db.ai_actions.find({
                "status": ActionStatus.PENDING.value,
                "expires_at": {"$lt": datetime.now()}
            }).to_list(length=None)
            
            for action_data in expired_actions:
                try:
                    action = AIAction(**action_data)
                    await self._mark_action_expired(action)
                except Exception as e:
                    logger.error(f"Failed to mark action as expired {action_data.get('action_id')}: {str(e)}")
            
            if expired_actions:
                logger.info(f"Marked {len(expired_actions)} actions as expired")
                
        except Exception as e:
            logger.error(f"Failed to check expired actions: {str(e)}")
    
    async def _send_action_reminder(self, action: AIAction):
        """Send reminder notification for pending action"""
        try:
            # Send mobile notification
            result = await mobile_notifications_service.send_action_reminder(action)
            
            if result["success"]:
                logger.info(f"Sent reminder for action {action.action_id}")
            else:
                logger.warning(f"Failed to send reminder for action {action.action_id}: {result.get('error')}")
                
        except Exception as e:
            logger.error(f"Failed to send action reminder: {str(e)}")
    
    async def _mark_action_expired(self, action: AIAction):
        """Mark action as expired and send notification"""
        try:
            db = await get_mongodb()
            
            # Update action status
            await db.ai_actions.update_one(
                {"action_id": action.action_id},
                {
                    "$set": {
                        "status": ActionStatus.EXPIRED.value,
                        "expired_at": datetime.now()
                    }
                }
            )
            
            # Send expiration notification
            await mobile_notifications_service.send_custom_notification(
                owner_id=action.owner_id,
                title=f"⏰ Action Expired: {action.action_type.value.replace('_', ' ').title()}",
                message="Your AI action approval has expired. You can ask the AI to recreate it if needed.",
                data={
                    "action_id": action.action_id,
                    "action_type": action.action_type.value,
                    "expired_at": datetime.now().isoformat(),
                    "original_request": action.owner_request
                }
            )
            
            logger.info(f"Marked action {action.action_id} as expired")
            
        except Exception as e:
            logger.error(f"Failed to mark action as expired: {str(e)}")
    
    async def get_timeout_stats(self) -> Dict[str, Any]:
        """Get statistics about action timeouts"""
        try:
            db = await get_mongodb()
            
            # Get stats for last 30 days
            start_date = datetime.now() - timedelta(days=30)
            
            pipeline = [
                {
                    "$match": {
                        "created_at": {"$gte": start_date}
                    }
                },
                {
                    "$group": {
                        "_id": "$status",
                        "count": {"$sum": 1},
                        "action_types": {"$push": "$action_type"}
                    }
                }
            ]
            
            results = await db.ai_actions.aggregate(pipeline).to_list(length=None)
            
            stats = {
                "total_actions": 0,
                "pending_actions": 0,
                "approved_actions": 0,
                "rejected_actions": 0,
                "expired_actions": 0,
                "completion_rate": 0.0,
                "expiration_rate": 0.0
            }
            
            for result in results:
                status = result["_id"]
                count = result["count"]
                stats["total_actions"] += count
                
                if status == ActionStatus.PENDING.value:
                    stats["pending_actions"] = count
                elif status == ActionStatus.APPROVED.value:
                    stats["approved_actions"] = count
                elif status == ActionStatus.REJECTED.value:
                    stats["rejected_actions"] = count
                elif status == ActionStatus.EXPIRED.value:
                    stats["expired_actions"] = count
            
            # Calculate rates
            if stats["total_actions"] > 0:
                completed_actions = stats["approved_actions"] + stats["rejected_actions"]
                stats["completion_rate"] = round(completed_actions / stats["total_actions"] * 100, 1)
                stats["expiration_rate"] = round(stats["expired_actions"] / stats["total_actions"] * 100, 1)
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get timeout stats: {str(e)}")
            return {}
    
    async def extend_action_timeout(self, action_id: str, additional_hours: int = 1) -> bool:
        """Extend timeout for specific action"""
        try:
            db = await get_mongodb()
            
            new_expiry = datetime.now() + timedelta(hours=additional_hours)
            
            result = await db.ai_actions.update_one(
                {
                    "action_id": action_id,
                    "status": ActionStatus.PENDING.value
                },
                {
                    "$set": {
                        "expires_at": new_expiry,
                        "reminder_sent": False  # Reset reminder flag
                    }
                }
            )
            
            if result.modified_count > 0:
                logger.info(f"Extended timeout for action {action_id} by {additional_hours} hours")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to extend action timeout: {str(e)}")
            return False
    
    async def get_pending_actions_summary(self, owner_id: str) -> Dict[str, Any]:
        """Get summary of pending actions for owner"""
        try:
            db = await get_mongodb()
            
            # Get pending actions
            pending_actions = await db.ai_actions.find({
                "owner_id": owner_id,
                "status": ActionStatus.PENDING.value,
                "expires_at": {"$gte": datetime.now()}
            }).sort("expires_at", 1).to_list(length=None)
            
            summary = {
                "total_pending": len(pending_actions),
                "urgent_actions": 0,
                "expires_soon": 0,
                "actions_by_type": {},
                "next_expiring": None
            }
            
            now = datetime.now()
            urgent_threshold = now + timedelta(minutes=15)
            soon_threshold = now + timedelta(hours=1)
            
            for action in pending_actions:
                expires_at = action["expires_at"]
                action_type = action["action_type"]
                
                # Count by type
                summary["actions_by_type"][action_type] = summary["actions_by_type"].get(action_type, 0) + 1
                
                # Count urgent and expires soon
                if expires_at <= urgent_threshold:
                    summary["urgent_actions"] += 1
                elif expires_at <= soon_threshold:
                    summary["expires_soon"] += 1
                
                # Track next expiring
                if not summary["next_expiring"] or expires_at < summary["next_expiring"]["expires_at"]:
                    summary["next_expiring"] = {
                        "action_id": action["action_id"],
                        "action_type": action_type,
                        "expires_at": expires_at,
                        "minutes_left": int((expires_at - now).total_seconds() / 60)
                    }
            
            return summary
            
        except Exception as e:
            logger.error(f"Failed to get pending actions summary: {str(e)}")
            return {}


# Global instance
action_timeout_service = ActionTimeoutService()