"""
MongoDB Database Operations

Async operations for MongoDB collections including users, conversations,
events, and analytics data.
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.config.database import get_mongodb
from app.models.user import UserProfile, UserBehaviorEvent, UserStats
from app.models.conversation import (
    Conversation, ChatMessage, SessionContext, ConversationAnalytics
)

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.business import BusinessInsightResponse, BusinessQuery, VoiceQuery


logger = logging.getLogger(__name__)

# User Operations

async def get_user_profile(user_id: str) -> Optional[UserProfile]:
    """
    Get user profile by user ID
    
    Args:
        user_id: User identifier
        
    Returns:
        UserProfile or None if not found
    """
    try:
        db = await get_mongodb()
        
        user_data = await db.user_profiles.find_one({"universal_id": user_id})
        
        if user_data:
            return UserProfile(**user_data)
        return None
        
    except Exception as e:
        logger.error(f"Failed to get user profile for {user_id}: {str(e)}")
        return None

async def create_user_profile(user_profile: UserProfile) -> bool:
    """
    Create new user profile
    
    Args:
        user_profile: UserProfile instance
        
    Returns:
        bool: Success status
    """
    try:
        db = await get_mongodb()
        
        user_data = user_profile.dict()
        user_data["created_at"] = datetime.now()
        user_data["updated_at"] = datetime.now()
        
        await db.user_profiles.insert_one(user_data)
        
        logger.info(f"Created user profile for {user_profile.universal_id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to create user profile: {str(e)}")
        return False

async def update_user_profile(user_id: str, update_data: Dict[str, Any]) -> bool:
    """
    Update user profile
    
    Args:
        user_id: User identifier
        update_data: Fields to update
        
    Returns:
        bool: Success status
    """
    try:
        db = await get_mongodb()
        
        update_data["updated_at"] = datetime.now()
        
        result = await db.user_profiles.update_one(
            {"universal_id": user_id},
            {"$set": update_data}
        )
        
        return result.modified_count > 0
        
    except Exception as e:
        logger.error(f"Failed to update user profile for {user_id}: {str(e)}")
        return False

async def get_user_by_email(email: str) -> Optional[UserProfile]:
    """
    Get user profile by email
    
    Args:
        email: User email address
        
    Returns:
        UserProfile or None if not found
    """
    try:
        db = await get_mongodb()
        
        user_data = await db.user_profiles.find_one({"email": email})
        
        if user_data:
            return UserProfile(**user_data)
        return None
        
    except Exception as e:
        logger.error(f"Failed to get user by email {email}: {str(e)}")
        return None

# Conversation Operations

async def get_conversation_history(
    user_id: str,
    conversation_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
) -> List[ChatMessage]:
    """
    Get conversation history for user
    
    Args:
        user_id: User identifier
        conversation_id: Optional specific conversation ID
        limit: Maximum number of messages
        offset: Offset for pagination
        
    Returns:
        List of ChatMessage objects
    """
    try:
        db = await get_mongodb()
        
        query = {"user_id": user_id}
        if conversation_id:
            query["conversation_id"] = conversation_id
        
        # Get conversations sorted by date
        conversations = await db.conversations.find(query).sort("updated_at", -1).to_list(length=10)
        
        messages = []
        
        for conv in conversations:
            conv_messages = conv.get("messages", [])
            for msg_data in conv_messages:
                try:
                    message = ChatMessage(**msg_data)
                    messages.append(message)
                except Exception as e:
                    logger.warning(f"Failed to parse message: {str(e)}")
                    continue
        
        # Sort messages by timestamp and apply pagination
        messages.sort(key=lambda x: x.timestamp)
        
        return messages[offset:offset + limit]
        
    except Exception as e:
        logger.error(f"Failed to get conversation history for {user_id}: {str(e)}")
        return []

async def get_conversations_list(
    user_id: str,
    limit: int = 20,
    offset: int = 0
) -> List[Dict[str, Any]]:
    """
    Get list of conversations for user
    
    Args:
        user_id: User identifier
        limit: Maximum number of conversations
        offset: Offset for pagination
        
    Returns:
        List of conversation summaries
    """
    try:
        db = await get_mongodb()
        
        # Get conversations sorted by most recent first
        conversations = await db.conversations.find(
            {"user_id": user_id}
        ).sort("updated_at", -1).skip(offset).limit(limit).to_list(length=limit)
        
        conversation_list = []
        for conv in conversations:
            # Get last message for preview
            messages = conv.get("messages", [])
            last_message = messages[-1] if messages else None
            
            # Create conversation summary
            conversation_summary = {
                "id": conv.get("_id", conv.get("id")),
                "title": conv.get("title") or (
                    last_message.get("content", "")[:50] + "..." if last_message else "New Conversation"
                ),
                "created_at": conv.get("created_at"),
                "updated_at": conv.get("updated_at"),
                "message_count": len(messages),
                "last_message": {
                    "content": last_message.get("content", "") if last_message else "",
                    "role": last_message.get("role", "user") if last_message else "user",
                    "timestamp": last_message.get("timestamp") if last_message else None
                } if last_message else None,
                "status": conv.get("status", "active")
            }
            
            conversation_list.append(conversation_summary)
        
        return conversation_list
        
    except Exception as e:
        logger.error(f"Failed to get conversations list for {user_id}: {str(e)}")
        return []

async def save_conversation_message(
    user_id: str,
    message: ChatMessage,
    conversation_id: Optional[str] = None
) -> bool:
    """
    Save message to conversation
    
    Args:
        user_id: User identifier
        message: ChatMessage to save
        conversation_id: Optional conversation ID
        
    Returns:
        bool: Success status
    """
    try:
        db = await get_mongodb()
        
        # If no conversation_id provided, get or create active conversation
        if not conversation_id:
            conversation_id = await get_or_create_active_conversation(user_id)
        
        # Update conversation with new message (upsert creates if doesn't exist)
        result = await db.conversations.update_one(
            {"conversation_id": conversation_id},
            {
                "$push": {"messages": message.dict()},
                "$inc": {"message_count": 1},
                "$set": {"updated_at": datetime.now()},
                "$setOnInsert": {
                    "user_id": user_id,
                    "created_at": datetime.now(),
                    "status": "active"
                }
            },
            upsert=True
        )
        
        return result.modified_count > 0 or result.upserted_id is not None
        
    except Exception as e:
        logger.error(f"Failed to save conversation message: {str(e)}")
        return False

async def get_or_create_active_conversation(user_id: str, session_id: Optional[str] = None) -> str:
    """
    Get active conversation or create new one
    
    Args:
        user_id: User identifier
        session_id: Optional session ID
        
    Returns:
        str: Conversation ID
    """
    try:
        db = await get_mongodb()
        
        # Look for active conversation in last 24 hours
        cutoff_time = datetime.now() - timedelta(hours=24)
        
        active_conv = await db.conversations.find_one({
            "user_id": user_id,
            "status": "active",
            "updated_at": {"$gte": cutoff_time}
        })
        
        if active_conv:
            # Handle field mapping: conversation documents may have 'id' or 'conversation_id' field
            conv_id = active_conv.get("conversation_id") or active_conv.get("id")
            if conv_id:
                return conv_id
            else:
                # Fallback to MongoDB's _id field
                return str(active_conv["_id"])
        
        # Create new conversation
        conversation_id = f"conv_{user_id}_{int(datetime.now().timestamp())}"
        
        conversation = Conversation(
            conversation_id=conversation_id,
            user_id=user_id,
            session_id=session_id or f"sess_{user_id}_{int(datetime.now().timestamp())}"
        )
        
        await db.conversations.insert_one(conversation.dict())
        
        return conversation_id
        
    except Exception as e:
        logger.error(f"Failed to get/create active conversation: {str(e)}")
        return f"fallback_conv_{user_id}_{int(datetime.now().timestamp())}"

async def end_conversation(conversation_id: str) -> bool:
    """
    End/close a conversation
    
    Args:
        conversation_id: Conversation identifier
        
    Returns:
        bool: Success status
    """
    try:
        db = await get_mongodb()
        
        result = await db.conversations.update_one(
            {"conversation_id": conversation_id},
            {
                "$set": {
                    "status": "ended",
                    "ended_at": datetime.now(),
                    "updated_at": datetime.now()
                }
            }
        )
        
        return result.modified_count > 0
        
    except Exception as e:
        logger.error(f"Failed to end conversation {conversation_id}: {str(e)}")
        return False

# User Behavior Tracking

async def track_user_event(event: UserBehaviorEvent) -> bool:
    """
    Track user behavior event
    
    Args:
        event: UserBehaviorEvent to track
        
    Returns:
        bool: Success status
    """
    try:
        db = await get_mongodb()
        
        event_data = event.dict()
        event_data["created_at"] = datetime.now()
        
        await db.user_events.insert_one(event_data)
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to track user event: {str(e)}")
        return False

async def get_user_behavior_events(
    user_id: str,
    event_types: Optional[List[str]] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 100
) -> List[UserBehaviorEvent]:
    """
    Get user behavior events
    
    Args:
        user_id: User identifier
        event_types: Optional list of event types to filter
        start_date: Optional start date filter
        end_date: Optional end date filter
        limit: Maximum number of events
        
    Returns:
        List of UserBehaviorEvent objects
    """
    try:
        db = await get_mongodb()
        
        query = {"user_id": user_id}
        
        if event_types:
            query["event_type"] = {"$in": event_types}
        
        if start_date or end_date:
            date_filter = {}
            if start_date:
                date_filter["$gte"] = start_date
            if end_date:
                date_filter["$lte"] = end_date
            query["timestamp"] = date_filter
        
        events_data = await db.user_events.find(query).sort("timestamp", -1).limit(limit).to_list(length=limit)
        
        events = []
        for event_data in events_data:
            try:
                event = UserBehaviorEvent(**event_data)
                events.append(event)
            except Exception as e:
                logger.warning(f"Failed to parse event: {str(e)}")
                continue
        
        return events
        
    except Exception as e:
        logger.error(f"Failed to get user behavior events: {str(e)}")
        return []

# Analytics and Reporting

async def get_user_stats(user_id: str) -> Optional[UserStats]:
    """
    Calculate user statistics
    
    Args:
        user_id: User identifier
        
    Returns:
        UserStats or None if calculation fails
    """
    try:
        db = await get_mongodb()
        
        # Get user events for analysis
        events = await get_user_behavior_events(user_id, limit=1000)
        
        # Get conversation data
        conversations = await db.conversations.find({"user_id": user_id}).to_list(length=None)
        
        # Calculate statistics
        total_sessions = len(set(event.session_id for event in events))
        total_messages = sum(1 for event in events if event.event_type == "chat_message")
        
        # Calculate session durations
        session_durations = []
        for session_id in set(event.session_id for event in events):
            session_events = [e for e in events if e.session_id == session_id]
            if len(session_events) > 1:
                duration = (max(e.timestamp for e in session_events) - 
                           min(e.timestamp for e in session_events)).total_seconds() / 60
                session_durations.append(duration)
        
        avg_session_duration = sum(session_durations) / len(session_durations) if session_durations else 0
        
        # Get recommendation interactions
        rec_interactions = await db.recommendation_interactions.find({"user_id": user_id}).to_list(length=None)
        
        ai_recommendations_received = len([r for r in rec_interactions if r.get("interaction_type") == "received"])
        ai_recommendations_clicked = len([r for r in rec_interactions if r.get("interaction_type") == "clicked"])
        
        ai_conversion_rate = (ai_recommendations_clicked / ai_recommendations_received 
                             if ai_recommendations_received > 0 else 0.0)
        
        stats = UserStats(
            user_id=user_id,
            total_sessions=total_sessions,
            total_messages=total_messages,
            avg_session_duration=avg_session_duration,
            ai_recommendations_received=ai_recommendations_received,
            ai_recommendations_clicked=ai_recommendations_clicked,
            ai_recommendation_conversion_rate=ai_conversion_rate
        )
        
        return stats
        
    except Exception as e:
        logger.error(f"Failed to calculate user stats for {user_id}: {str(e)}")
        return None

async def get_conversation_analytics(conversation_id: str) -> Optional[ConversationAnalytics]:
    """
    Get analytics for a specific conversation
    
    Args:
        conversation_id: Conversation identifier
        
    Returns:
        ConversationAnalytics or None if not found
    """
    try:
        db = await get_mongodb()
        
        conversation = await db.conversations.find_one({"conversation_id": conversation_id})
        
        if not conversation:
            return None
        
        messages = conversation.get("messages", [])
        
        # Calculate metrics
        total_messages = len(messages)
        user_messages = sum(1 for msg in messages if msg.get("role") == "user")
        assistant_messages = sum(1 for msg in messages if msg.get("role") == "assistant")
        
        # Calculate duration
        if messages:
            start_time = min(datetime.fromisoformat(msg["timestamp"]) for msg in messages if "timestamp" in msg)
            end_time = max(datetime.fromisoformat(msg["timestamp"]) for msg in messages if "timestamp" in msg)
            duration_minutes = (end_time - start_time).total_seconds() / 60
        else:
            duration_minutes = 0
        
        # Count function calls and recommendations
        function_calls_made = sum(1 for msg in messages if msg.get("function_result"))
        recommendations_provided = sum(len(msg.get("recommendations", [])) for msg in messages)
        
        # Calculate processing metrics
        processing_times = [msg.get("processing_time", 0) for msg in messages if msg.get("processing_time")]
        avg_processing_time = sum(processing_times) / len(processing_times) if processing_times else 0
        
        total_tokens = sum(msg.get("tokens_used", 0) for msg in messages)
        
        analytics = ConversationAnalytics(
            conversation_id=conversation_id,
            user_id=conversation["user_id"],
            total_messages=total_messages,
            user_messages=user_messages,
            assistant_messages=assistant_messages,
            duration_minutes=duration_minutes,
            avg_response_time=avg_processing_time,
            conversation_quality_score=0.8,  # Placeholder
            function_calls_made=function_calls_made,
            successful_function_calls=function_calls_made,  # Placeholder
            avg_processing_time=avg_processing_time,
            total_tokens_used=total_tokens,
            recommendations_provided=recommendations_provided,
            recommendations_clicked=0,  # Would need tracking
            conversion_achieved=False,  # Would need tracking
            escalated_to_human=False  # Would need tracking
        )
        
        return analytics
        
    except Exception as e:
        logger.error(f"Failed to get conversation analytics for {conversation_id}: {str(e)}")
        return None

# Session Management

async def save_session_context(session_context: SessionContext) -> bool:
    """
    Save session context to MongoDB
    
    Args:
        session_context: SessionContext to save
        
    Returns:
        bool: Success status
    """
    try:
        db = await get_mongodb()
        
        session_data = session_context.dict()
        session_data["updated_at"] = datetime.now()
        
        await db.user_sessions.update_one(
            {"session_id": session_context.session_id},
            {"$set": session_data},
            upsert=True
        )
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to save session context: {str(e)}")
        return False

async def get_session_context(session_id: str) -> Optional[SessionContext]:
    """
    Get session context by session ID
    
    Args:
        session_id: Session identifier
        
    Returns:
        SessionContext or None if not found
    """
    try:
        db = await get_mongodb()
        
        session_data = await db.user_sessions.find_one({"session_id": session_id})
        
        if session_data:
            return SessionContext(**session_data)
        return None
        
    except Exception as e:
        logger.error(f"Failed to get session context for {session_id}: {str(e)}")
        return None

# Bulk Operations

async def bulk_insert_events(events: List[UserBehaviorEvent]) -> bool:
    """
    Bulk insert user behavior events
    
    Args:
        events: List of UserBehaviorEvent objects
        
    Returns:
        bool: Success status
    """
    try:
        if not events:
            return True
        
        db = await get_mongodb()
        
        events_data = [event.dict() for event in events]
        for event_data in events_data:
            event_data["created_at"] = datetime.now()
        
        await db.user_events.insert_many(events_data)
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to bulk insert events: {str(e)}")
        return False

# Voice Query and Business Intelligence Persistence

async def save_voice_query(voice_query: "VoiceQuery") -> bool:
    """
    Save voice query for analytics and auditing
    
    Args:
        voice_query: VoiceQuery object to save
        
    Returns:
        bool: Success status
    """
    try:
        db = await get_mongodb()
        
        query_data = voice_query.dict()
        query_data["created_at"] = datetime.now()
        
        await db.voice_queries.insert_one(query_data)
        
        logger.info(f"Saved voice query for user {voice_query.user_id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to save voice query: {str(e)}")
        return False

async def save_business_query(business_query: "BusinessQuery", response: "BusinessInsightResponse") -> bool:
    """
    Save business intelligence query and response for analytics
    
    Args:
        business_query: BusinessQuery object
        response: BusinessInsightResponse object
        
    Returns:
        bool: Success status
    """
    try:
        db = await get_mongodb()
        
        query_data = {
            "query_id": response.query_id,
            "user_id": business_query.user_id,
            "query_text": business_query.query_text,
            "query_type": business_query.query_type.value,
            "time_frame": business_query.time_frame.value if business_query.time_frame else None,
            "start_date": business_query.start_date.isoformat() if business_query.start_date else None,
            "end_date": business_query.end_date.isoformat() if business_query.end_date else None,
            "filters": business_query.filters,
            "response_summary": response.executive_summary,
            "insights_count": len(response.insights),
            "recommendations_count": len(response.recommendations),
            "processing_time": response.processing_time,
            "created_at": datetime.now()
        }
        
        await db.business_queries.insert_one(query_data)
        
        logger.info(f"Saved business query {response.query_id} for user {business_query.user_id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to save business query: {str(e)}")
        return False

async def get_voice_query_history(
    user_id: str,
    limit: int = 50,
    offset: int = 0
) -> List[Dict[str, Any]]:
    """
    Get voice query history for user
    
    Args:
        user_id: User identifier
        limit: Maximum number of queries
        offset: Offset for pagination
        
    Returns:
        List of voice query data
    """
    try:
        db = await get_mongodb()
        
        queries = await db.voice_queries.find(
            {"user_id": user_id}
        ).sort("created_at", -1).skip(offset).limit(limit).to_list(length=limit)
        
        return queries
        
    except Exception as e:
        logger.error(f"Failed to get voice query history for {user_id}: {str(e)}")
        return []

async def get_business_query_analytics(
    user_id: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    query_type: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get business intelligence query analytics
    
    Args:
        user_id: Optional user filter
        start_date: Optional start date filter
        end_date: Optional end date filter
        query_type: Optional query type filter
        
    Returns:
        Dict with analytics data
    """
    try:
        db = await get_mongodb()
        
        # Build query filter
        match_filter = {}
        if user_id:
            match_filter["user_id"] = user_id
        if start_date or end_date:
            date_filter = {}
            if start_date:
                date_filter["$gte"] = start_date
            if end_date:
                date_filter["$lte"] = end_date
            match_filter["created_at"] = date_filter
        if query_type:
            match_filter["query_type"] = query_type
        
        # Aggregation pipeline
        pipeline = [
            {"$match": match_filter},
            {"$group": {
                "_id": None,
                "total_queries": {"$sum": 1},
                "unique_users": {"$addToSet": "$user_id"},
                "avg_processing_time": {"$avg": "$processing_time"},
                "query_types": {"$push": "$query_type"},
                "avg_insights_count": {"$avg": "$insights_count"},
                "avg_recommendations_count": {"$avg": "$recommendations_count"}
            }},
            {"$project": {
                "total_queries": 1,
                "unique_user_count": {"$size": "$unique_users"},
                "avg_processing_time": {"$round": ["$avg_processing_time", 2]},
                "query_type_distribution": 1,
                "avg_insights_count": {"$round": ["$avg_insights_count", 1]},
                "avg_recommendations_count": {"$round": ["$avg_recommendations_count", 1]}
            }}
        ]
        
        result = await db.business_queries.aggregate(pipeline).to_list(length=1)
        
        if result:
            # Process query type distribution
            query_types = result[0].get("query_types", [])
            type_distribution = {}
            for qt in query_types:
                type_distribution[qt] = type_distribution.get(qt, 0) + 1
            
            result[0]["query_type_distribution"] = type_distribution
            return result[0]
        else:
            return {
                "total_queries": 0,
                "unique_user_count": 0,
                "avg_processing_time": 0,
                "query_type_distribution": {},
                "avg_insights_count": 0,
                "avg_recommendations_count": 0
            }
        
    except Exception as e:
        logger.error(f"Failed to get business query analytics: {str(e)}")
        return {}

async def track_recommendation_interaction(
    user_id: str,
    recommendation_id: str,
    interaction_type: str,
    recommendation_data: Optional[Dict[str, Any]] = None
) -> bool:
    """
    Track user interactions with AI recommendations
    
    Args:
        user_id: User identifier
        recommendation_id: Unique recommendation ID
        interaction_type: Type of interaction (received, viewed, clicked, converted)
        recommendation_data: Optional recommendation details
        
    Returns:
        bool: Success status
    """
    try:
        db = await get_mongodb()
        
        interaction_data = {
            "user_id": user_id,
            "recommendation_id": recommendation_id,
            "interaction_type": interaction_type,
            "recommendation_data": recommendation_data or {},
            "timestamp": datetime.now(),
            "created_at": datetime.now()
        }
        
        await db.recommendation_interactions.insert_one(interaction_data)
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to track recommendation interaction: {str(e)}")
        return False

# Cleanup Operations

async def cleanup_old_sessions(days_old: int = 7) -> int:
    """
    Clean up old inactive sessions
    
    Args:
        days_old: Number of days to consider session old
        
    Returns:
        int: Number of sessions cleaned up
    """
    try:
        db = await get_mongodb()
        
        cutoff_date = datetime.now() - timedelta(days=days_old)
        
        result = await db.user_sessions.delete_many({
            "last_activity": {"$lt": cutoff_date},
            "is_active": False
        })
        
        logger.info(f"Cleaned up {result.deleted_count} old sessions")
        return result.deleted_count
        
    except Exception as e:
        logger.error(f"Failed to cleanup old sessions: {str(e)}")
        return 0

async def cleanup_old_events(days_old: int = 90) -> int:
    """
    Clean up old user behavior events
    
    Args:
        days_old: Number of days to keep events
        
    Returns:
        int: Number of events cleaned up
    """
    try:
        db = await get_mongodb()
        
        cutoff_date = datetime.now() - timedelta(days=days_old)
        
        result = await db.user_events.delete_many({
            "timestamp": {"$lt": cutoff_date}
        })
        
        logger.info(f"Cleaned up {result.deleted_count} old events")
        return result.deleted_count
        
    except Exception as e:
        logger.error(f"Failed to cleanup old events: {str(e)}")
        return 0

async def get_active_conversations() -> List[Dict[str, Any]]:
    """
    Get all active conversations that need admin attention
    """
    try:
        db = await get_mongodb()
        
        # Get conversations with recent activity
        recent_time = datetime.now() - timedelta(hours=24)
        
        pipeline = [
            {
                "$match": {
                    "timestamp": {"$gte": recent_time}
                }
            },
            {
                "$group": {
                    "_id": "$conversation_id",
                    "user_id": {"$first": "$user_id"},
                    "last_message": {"$last": "$content"},
                    "last_message_at": {"$last": "$timestamp"},
                    "handoff_requested": {"$max": {"$cond": [{"$eq": ["$message_type", "handoff_request"]}, True, False]}},
                    "handoff_reason": {"$last": {"$cond": [{"$eq": ["$message_type", "handoff_request"]}, "$metadata.handoff_reason", None]}},
                    "admin_active": {"$max": {"$cond": [{"$eq": ["$metadata.from_admin", True]}, True, False]}}
                }
            },
            {
                "$match": {
                    "$or": [
                        {"handoff_requested": True},
                        {"admin_active": True}
                    ]
                }
            }
        ]
        
        conversations = []
        async for doc in db.conversations.aggregate(pipeline):
            conversations.append({
                "conversation_id": doc["_id"],
                "user_id": doc["user_id"],
                "last_message": doc["last_message"],
                "last_message_at": doc["last_message_at"],
                "handoff_requested": doc["handoff_requested"],
                "handoff_reason": doc["handoff_reason"],
                "admin_active": doc["admin_active"],
                "current_status": "handoff_requested" if doc["handoff_requested"] else "admin_active"
            })
        
        return conversations
        
    except Exception as e:
        logger.error(f"Failed to get active conversations: {str(e)}")
        return []

async def delete_conversation(conversation_id: str, user_email: str = None) -> bool:
    """
    Delete a conversation from the database
    
    Args:
        conversation_id: ID of the conversation to delete
        user_email: Optional user email for permission check
        
    Returns:
        bool: True if conversation was deleted, False otherwise
    """
    try:
        db = await get_mongodb()
        
        # Build query - if user_email provided, ensure user owns the conversation
        query = {"conversation_id": conversation_id}
        if user_email:
            # Extract username from email for additional matching
            username = user_email.split("@")[0] if "@" in user_email else user_email
            
            query["$or"] = [
                {"user_id": user_email},
                {"owner_id": user_email},
                {"user_email": user_email},
                {"user_id": username},
                {"owner_id": username},
                # Check if conversation_id contains username pattern
                {"conversation_id": {"$regex": username, "$options": "i"}}
            ]
        
        # First check if conversation exists
        existing_conv = await db.conversations.find_one(query)
        if not existing_conv:
            logger.warning(f"No conversation found to delete: {conversation_id} for user {user_email}")
            return False
        
        # Delete the conversation
        result = await db.conversations.delete_one(query)
        
        if result.deleted_count > 0:
            logger.info(f"Deleted conversation {conversation_id} for user {user_email}")
            return True
        else:
            logger.warning(f"Failed to delete conversation {conversation_id} for user {user_email}")
            return False
            
    except Exception as e:
        logger.error(f"Failed to delete conversation {conversation_id}: {str(e)}")
        return False

async def update_conversation_title(conversation_id: str, title: str, user_email: str = None) -> bool:
    """
    Update the title of a conversation
    
    Args:
        conversation_id: ID of the conversation to update
        title: New title for the conversation
        user_email: Optional user email for permission check
        
    Returns:
        bool: True if title was updated, False otherwise
    """
    try:
        db = await get_mongodb()
        
        # Build query - if user_email provided, ensure user owns the conversation
        query = {"conversation_id": conversation_id}
        if user_email:
            # Extract username from email for additional matching
            username = user_email.split("@")[0] if "@" in user_email else user_email
            
            query["$or"] = [
                {"user_id": user_email},
                {"owner_id": user_email},
                {"user_email": user_email},
                {"user_id": username},
                {"owner_id": username},
                # Check if conversation_id contains username pattern
                {"conversation_id": {"$regex": username, "$options": "i"}}
            ]
        
        # Update the conversation title
        result = await db.conversations.update_one(
            query,
            {
                "$set": {
                    "title": title,
                    "updated_at": datetime.now()
                }
            }
        )
        
        if result.modified_count > 0:
            logger.info(f"Updated title for conversation {conversation_id} to: {title}")
            return True
        else:
            logger.warning(f"No conversation found to update title: {conversation_id} for user {user_email}")
            return False
            
    except Exception as e:
        logger.error(f"Failed to update conversation title {conversation_id}: {str(e)}")
        return False

async def update_conversation_status(
    conversation_id: str,
    status: str,
    handoff_requested: bool = False,
    handoff_reason: Optional[str] = None,
    handoff_requested_at: Optional[datetime] = None,
    admin_user_id: Optional[str] = None,
    admin_name: Optional[str] = None,
    admin_joined_at: Optional[datetime] = None,
    is_admin_active: bool = False
):
    """
    Update conversation status in database
    """
    try:
        db = await get_mongodb()
        
        # Update or create conversation status document
        update_data = {
            "conversation_id": conversation_id,
            "status": status,
            "handoff_requested": handoff_requested,
            "is_admin_active": is_admin_active,
            "last_updated": datetime.now()
        }
        
        if handoff_reason:
            update_data["handoff_reason"] = handoff_reason
        if handoff_requested_at:
            update_data["handoff_requested_at"] = handoff_requested_at
        if admin_user_id:
            update_data["admin_user_id"] = admin_user_id
        if admin_name:
            update_data["admin_name"] = admin_name
        if admin_joined_at:
            update_data["admin_joined_at"] = admin_joined_at
        
        await db.conversation_status.update_one(
            {"conversation_id": conversation_id},
            {"$set": update_data},
            upsert=True
        )
        
    except Exception as e:
        logger.error(f"Failed to update conversation status: {str(e)}")
        raise