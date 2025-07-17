"""
Business Chat Service

Manages multi-session chat system for business owners with memory and session management.
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.business_chat import (
    BusinessChatSession, BusinessChatMessage, BusinessMemoryProfile,
    BusinessSettings, BusinessNotification, CustomerEmailCampaign,
    ChatSessionStatus, CreateChatSessionRequest, SendBusinessMessageRequest
)
from app.services.business_ai_service import business_ai_service
from app.services.voice_service import voice_business_ai
from app.database.mongodb import get_mongodb
from app.config.database import get_neo4j

logger = logging.getLogger(__name__)

class BusinessChatService:
    """Service for managing business chat sessions and memory"""
    
    def __init__(self):
        self.db: Optional[AsyncIOMotorDatabase] = None
        self.session_cleanup_task: Optional[asyncio.Task] = None
        
    async def initialize(self):
        """Initialize the service"""
        self.db = await get_mongodb()
        # Start background session cleanup task
        self.session_cleanup_task = asyncio.create_task(self._session_cleanup_loop())
        logger.info("Business Chat Service initialized")
    
    async def shutdown(self):
        """Shutdown the service"""
        if self.session_cleanup_task:
            self.session_cleanup_task.cancel()
            try:
                await self.session_cleanup_task
            except asyncio.CancelledError:
                pass
        logger.info("Business Chat Service shutdown")
    
    # Session Management
    
    async def create_chat_session(self, owner_id: str, request: CreateChatSessionRequest) -> BusinessChatSession:
        """Create a new chat session"""
        try:
            # Generate session name if not provided
            if not request.session_name:
                session_count = await self.get_active_session_count(owner_id)
                request.session_name = f"Chat {session_count + 1}"
            
            session = BusinessChatSession(
                owner_id=owner_id,
                session_name=request.session_name,
                business_focus=request.business_focus
            )
            
            # Save to MongoDB
            session_data = session.dict()
            session_data["_id"] = session.session_id
            await self.db.business_chat_sessions.insert_one(session_data)
            
            logger.info(f"Created chat session {session.session_id} for owner {owner_id}")
            return session
            
        except Exception as e:
            logger.error(f"Failed to create chat session: {str(e)}")
            raise
    
    async def get_chat_sessions(self, owner_id: str, include_expired: bool = False) -> List[BusinessChatSession]:
        """Get all chat sessions for a business owner"""
        try:
            query = {"owner_id": owner_id}
            if not include_expired:
                query["status"] = {"$in": [ChatSessionStatus.ACTIVE, ChatSessionStatus.INACTIVE]}
            
            cursor = self.db.business_chat_sessions.find(query).sort("last_activity", -1)
            sessions = []
            
            async for doc in cursor:
                doc["session_id"] = doc.pop("_id")
                session = BusinessChatSession(**doc)
                
                # Update expired sessions
                if session.is_expired() and session.status == ChatSessionStatus.ACTIVE:
                    session.status = ChatSessionStatus.EXPIRED
                    await self._update_session_status(session.session_id, ChatSessionStatus.EXPIRED)
                
                sessions.append(session)
            
            return sessions
            
        except Exception as e:
            logger.error(f"Failed to get chat sessions: {str(e)}")
            raise
    
    async def get_chat_session(self, session_id: str, owner_id: str) -> Optional[BusinessChatSession]:
        """Get a specific chat session"""
        try:
            doc = await self.db.business_chat_sessions.find_one({
                "_id": session_id,
                "owner_id": owner_id
            })
            
            if not doc:
                return None
            
            doc["session_id"] = doc.pop("_id")
            session = BusinessChatSession(**doc)
            
            # Check if expired
            if session.is_expired() and session.status == ChatSessionStatus.ACTIVE:
                session.status = ChatSessionStatus.EXPIRED
                await self._update_session_status(session_id, ChatSessionStatus.EXPIRED)
            
            return session
            
        except Exception as e:
            logger.error(f"Failed to get chat session {session_id}: {str(e)}")
            raise
    
    async def update_session_activity(self, session_id: str) -> bool:
        """Update session activity and extend expiration"""
        try:
            session = await self.get_chat_session(session_id, "")  # Skip owner check for internal use
            if not session:
                return False
            
            session.update_activity()
            
            await self.db.business_chat_sessions.update_one(
                {"_id": session_id},
                {
                    "$set": {
                        "last_activity": session.last_activity,
                        "expires_at": session.expires_at,
                        "status": session.status
                    }
                }
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to update session activity: {str(e)}")
            return False
    
    async def archive_session(self, session_id: str, owner_id: str) -> bool:
        """Archive a chat session"""
        try:
            result = await self.db.business_chat_sessions.update_one(
                {"_id": session_id, "owner_id": owner_id},
                {"$set": {"status": ChatSessionStatus.ARCHIVED}}
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"Failed to archive session {session_id}: {str(e)}")
            return False
    
    # Message Management
    
    async def send_message(self, owner_id: str, request: SendBusinessMessageRequest) -> Dict[str, Any]:
        """Send a message in a chat session and get AI response"""
        try:
            # Verify session exists and is active
            session = await self.get_chat_session(request.session_id, owner_id)
            if not session:
                raise ValueError("Session not found")
            
            if session.status not in [ChatSessionStatus.ACTIVE, ChatSessionStatus.INACTIVE]:
                raise ValueError("Session is not active")
            
            # Create user message
            user_message = BusinessChatMessage(
                session_id=request.session_id,
                owner_id=owner_id,
                role="user",
                content=request.message,
                priority=request.priority
            )
            
            # Save user message
            await self._save_message(user_message)
            
            # Update session activity
            await self.update_session_activity(request.session_id)
            
            # Get business context and memory
            business_context = await self._get_business_context(owner_id, request.session_id)
            
            # Process with AI service
            if request.voice_enabled:
                ai_result = await voice_business_ai.process_voice_query(
                    user_id=owner_id,
                    text_query=request.message,
                    voice_enabled=True,
                    conversation_context=business_context
                )
                
                ai_response = BusinessChatMessage(
                    session_id=request.session_id,
                    owner_id=owner_id,
                    role="assistant",
                    content=ai_result["text_response"],
                    processing_time=ai_result["processing_time"],
                    voice_enabled=True,
                    voice_data=ai_result.get("voice_response"),
                    function_calls=ai_result.get("function_calls", [])
                )
                
                quota_info = ai_result["quota_info"]
                
            else:
                ai_result = await business_ai_service.process_business_query(
                    owner_id=owner_id,
                    message=request.message,
                    conversation_id=request.session_id,
                    business_context=business_context
                )
                
                ai_response = BusinessChatMessage(
                    session_id=request.session_id,
                    owner_id=owner_id,
                    role="assistant",
                    content=ai_result.content,
                    processing_time=ai_result.processing_time,
                    tokens_used=ai_result.tokens_used,
                    function_calls=[call.dict() for call in ai_result.function_calls] if ai_result.function_calls else [],
                    business_intent=ai_result.user_intent
                )
                
                quota_info = None
            
            # Save AI response
            await self._save_message(ai_response)
            
            # Update session message count
            await self._increment_message_count(request.session_id)
            
            # Update business memory if applicable
            await self._update_business_memory(owner_id, user_message, ai_response)
            
            return {
                "user_message": user_message,
                "ai_response": ai_response,
                "session_updated": True,
                "quota_info": quota_info.dict() if quota_info else None
            }
            
        except Exception as e:
            logger.error(f"Failed to send message: {str(e)}")
            raise
    
    async def get_session_messages(self, session_id: str, owner_id: str, limit: int = 50) -> List[BusinessChatMessage]:
        """Get messages for a chat session"""
        try:
            # Verify session ownership
            session = await self.get_chat_session(session_id, owner_id)
            if not session:
                raise ValueError("Session not found")
            
            cursor = self.db.business_chat_messages.find({
                "session_id": session_id,
                "owner_id": owner_id
            }).sort("timestamp", -1).limit(limit)
            
            messages = []
            async for doc in cursor:
                doc["message_id"] = doc.pop("_id")
                message = BusinessChatMessage(**doc)
                messages.append(message)
            
            return list(reversed(messages))  # Return in chronological order
            
        except Exception as e:
            logger.error(f"Failed to get session messages: {str(e)}")
            raise
    
    # Business Settings and Memory
    
    async def get_business_settings(self, owner_id: str) -> Optional[BusinessSettings]:
        """Get business settings for an owner"""
        try:
            doc = await self.db.business_settings.find_one({"owner_id": owner_id})
            if not doc:
                return None
            
            return BusinessSettings(**doc)
            
        except Exception as e:
            logger.error(f"Failed to get business settings: {str(e)}")
            raise
    
    async def update_business_settings(self, owner_id: str, settings: Dict[str, Any]) -> BusinessSettings:
        """Update business settings"""
        try:
            settings["updated_at"] = datetime.now()
            
            result = await self.db.business_settings.update_one(
                {"owner_id": owner_id},
                {"$set": settings},
                upsert=True
            )
            
            # Return updated settings
            return await self.get_business_settings(owner_id)
            
        except Exception as e:
            logger.error(f"Failed to update business settings: {str(e)}")
            raise
    
    async def get_business_memory(self, owner_id: str) -> Optional[BusinessMemoryProfile]:
        """Get business memory profile"""
        try:
            doc = await self.db.business_memory_profiles.find_one({"owner_id": owner_id})
            if not doc:
                return None
            
            return BusinessMemoryProfile(**doc)
            
        except Exception as e:
            logger.error(f"Failed to get business memory: {str(e)}")
            raise
    
    # Notification Management
    
    async def create_notification(self, owner_id: str, notification: BusinessNotification) -> BusinessNotification:
        """Create a business notification"""
        try:
            notification.owner_id = owner_id
            notification_data = notification.dict()
            notification_data["_id"] = notification.notification_id
            
            await self.db.business_notifications.insert_one(notification_data)
            
            logger.info(f"Created notification {notification.notification_id} for owner {owner_id}")
            return notification
            
        except Exception as e:
            logger.error(f"Failed to create notification: {str(e)}")
            raise
    
    async def get_notifications(self, owner_id: str, unread_only: bool = False) -> List[BusinessNotification]:
        """Get notifications for a business owner"""
        try:
            query = {"owner_id": owner_id}
            if unread_only:
                query["is_read"] = False
            
            cursor = self.db.business_notifications.find(query).sort("created_at", -1)
            notifications = []
            
            async for doc in cursor:
                doc["notification_id"] = doc.pop("_id")
                notification = BusinessNotification(**doc)
                notifications.append(notification)
            
            return notifications
            
        except Exception as e:
            logger.error(f"Failed to get notifications: {str(e)}")
            raise
    
    # Email Campaign Management
    
    async def create_email_campaign(self, owner_id: str, campaign: CustomerEmailCampaign) -> CustomerEmailCampaign:
        """Create an email campaign"""
        try:
            campaign.owner_id = owner_id
            campaign_data = campaign.dict()
            campaign_data["_id"] = campaign.campaign_id
            
            await self.db.email_campaigns.insert_one(campaign_data)
            
            logger.info(f"Created email campaign {campaign.campaign_id} for owner {owner_id}")
            return campaign
            
        except Exception as e:
            logger.error(f"Failed to create email campaign: {str(e)}")
            raise
    
    # Helper Methods
    
    async def _save_message(self, message: BusinessChatMessage):
        """Save a message to MongoDB"""
        message_data = message.dict()
        message_data["_id"] = message.message_id
        await self.db.business_chat_messages.insert_one(message_data)
    
    async def _increment_message_count(self, session_id: str):
        """Increment message count for a session"""
        await self.db.business_chat_sessions.update_one(
            {"_id": session_id},
            {"$inc": {"message_count": 1}}
        )
    
    async def _update_session_status(self, session_id: str, status: ChatSessionStatus):
        """Update session status"""
        await self.db.business_chat_sessions.update_one(
            {"_id": session_id},
            {"$set": {"status": status}}
        )
    
    async def _get_business_context(self, owner_id: str, session_id: str) -> Dict[str, Any]:
        """Get business context for AI processing"""
        try:
            # Get recent messages for context
            recent_messages = await self.get_session_messages(session_id, owner_id, limit=10)
            
            # Get business settings
            settings = await self.get_business_settings(owner_id)
            
            # Get business memory
            memory = await self.get_business_memory(owner_id)
            
            return {
                "recent_messages": [msg.dict() for msg in recent_messages],
                "business_settings": settings.dict() if settings else {},
                "business_memory": memory.dict() if memory else {},
                "session_id": session_id
            }
            
        except Exception as e:
            logger.error(f"Failed to get business context: {str(e)}")
            return {}
    
    async def _update_business_memory(self, owner_id: str, user_message: BusinessChatMessage, ai_response: BusinessChatMessage):
        """Update business memory based on conversation"""
        try:
            # Extract insights from conversation
            # This would involve analyzing the conversation for business preferences, concerns, etc.
            # For now, just update the interaction timestamp
            
            await self.db.business_memory_profiles.update_one(
                {"owner_id": owner_id},
                {
                    "$set": {"updated_at": datetime.now()},
                    "$addToSet": {
                        "frequently_asked_topics": ai_response.business_intent
                    }
                },
                upsert=True
            )
            
        except Exception as e:
            logger.error(f"Failed to update business memory: {str(e)}")
    
    async def get_active_session_count(self, owner_id: str) -> int:
        """Get count of active sessions"""
        try:
            count = await self.db.business_chat_sessions.count_documents({
                "owner_id": owner_id,
                "status": ChatSessionStatus.ACTIVE
            })
            return count
            
        except Exception as e:
            logger.error(f"Failed to get active session count: {str(e)}")
            return 0
    
    async def _session_cleanup_loop(self):
        """Background task to cleanup expired sessions"""
        while True:
            try:
                await asyncio.sleep(300)  # Check every 5 minutes
                
                # Find expired sessions
                expired_time = datetime.now()
                await self.db.business_chat_sessions.update_many(
                    {
                        "expires_at": {"$lt": expired_time},
                        "status": ChatSessionStatus.ACTIVE
                    },
                    {"$set": {"status": ChatSessionStatus.EXPIRED}}
                )
                
                logger.debug("Session cleanup completed")
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Session cleanup error: {str(e)}")

# Global service instance
business_chat_service = BusinessChatService()