"""
Continuous Conversation Management Service

Implements continuous conversation without session limits:
- No session concept, just continuous conversation
- 20-minute inactive timer for memory consolidation
- Voice call integration and summarization
- Context building for every message
- Full integration with advanced memory system
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from openai import AsyncOpenAI

from app.config.settings import get_settings
from app.services.advanced_memory_service import AdvancedBusinessMemoryManager
from app.services.laravel_function_calling import LaravelFunctionCalling
from app.services.confusion_tracking_service import ConfusionTrackingService
from app.services.business_hours_service import BusinessHoursService, NotificationPriority, NotificationType
from app.models.advanced_memory import MessageRole, MessageType, MemoryContext

logger = logging.getLogger(__name__)
settings = get_settings()


class ContinuousConversationManager:
    """Manages continuous conversation without session limits"""
    
    def __init__(self):
        self.memory_manager = AdvancedBusinessMemoryManager()
        self.ai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.laravel_functions = LaravelFunctionCalling()
        self.confusion_service = ConfusionTrackingService()
        self.business_hours_service = BusinessHoursService()
        self.inactivity_threshold = 1200  # 20 minutes
        
    async def handle_message(self, user_id: str, message_content: str, message_type: str = "text") -> Dict[str, Any]:
        """Handle incoming message in continuous conversation"""
        try:
            # Create message data
            message_data = {
                "timestamp": datetime.now().isoformat(),
                "role": "user",
                "content": message_content,
                "message_type": message_type,
                "laravel_endpoints_used": [],
                "voice_call": message_type == "voice_call"
            }
            
            # Add to memory system
            await self.memory_manager.handle_message_interaction(user_id, message_data)
            
            # Get full context for AI processing
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            # Process with AI
            ai_response = await self.process_with_ai(message_content, context, user_id)
            
            # Save AI response to memory
            response_data = {
                "timestamp": datetime.now().isoformat(),
                "role": "assistant",
                "content": ai_response["response"],
                "intent": ai_response.get("intent", ""),
                "data_accessed": ai_response.get("data_accessed", []),
                "laravel_endpoints_used": ai_response.get("endpoints_used", []),
                "voice_call": message_type == "voice_call",
                "processing_time": ai_response.get("processing_time"),
                "tokens_used": ai_response.get("tokens_used")
            }
            
            await self.memory_manager.handle_message_interaction(user_id, response_data)
            
            return ai_response
            
        except Exception as e:
            logger.error(f"Failed to handle message for {user_id}: {str(e)}")
            return {
                "response": "I apologize, but I encountered an error processing your message. Please try again.",
                "error": str(e)
            }
    
    async def handle_voice_call(self, user_id: str, call_transcript: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Handle voice call conversation"""
        try:
            call_responses = []
            
            # Process entire call as conversation
            for message in call_transcript:
                response = await self.handle_message(
                    user_id=user_id,
                    message_content=message["content"],
                    message_type="voice_call"
                )
                call_responses.append(response)
            
            # After call ends, trigger immediate summarization if needed
            if await self.memory_manager.should_summarize_memory(user_id):
                await self.memory_manager.summarize_and_update_memory(user_id)
            
            return {
                "call_processed": True,
                "messages_processed": len(call_transcript),
                "responses": call_responses,
                "memory_summarized": True
            }
            
        except Exception as e:
            logger.error(f"Failed to handle voice call for {user_id}: {str(e)}")
            return {
                "call_processed": False,
                "error": str(e)
            }
    
    async def process_with_ai(self, message: str, context: MemoryContext, user_id: str) -> Dict[str, Any]:
        """Process message with AI using Laravel function calling and full context"""
        try:
            # Record start time for processing time calculation
            start_time = datetime.now()
            
            # Check if this is a business query that needs Laravel API access
            business_keywords = ["sales", "revenue", "products", "inventory", "customers", "orders", "analytics", "stats", "performance", "data"]
            needs_laravel_api = any(keyword in message.lower() for keyword in business_keywords)
            
            if needs_laravel_api:
                # Use Laravel function calling for business queries
                ai_response = await self.laravel_functions.process_business_query_with_functions(
                    user_id=user_id,
                    query=message
                )
                
                # Check for confusion and learn from it
                if ai_response.get("function_used"):
                    confusion_check = ai_response.get("confusion_check", {})
                    if confusion_check.get("has_potential_confusion"):
                        logger.warning(f"Potential confusion detected for user {user_id}: {confusion_check}")
                
                # Calculate processing time
                processing_time = (datetime.now() - start_time).total_seconds()
                
                return {
                    "response": ai_response.get("response", "I processed your business query."),
                    "intent": "business_query",
                    "data_accessed": ai_response.get("data_accessed", []),
                    "endpoints_used": ai_response.get("endpoints_used", []),
                    "function_used": ai_response.get("function_used"),
                    "function_parameters": ai_response.get("function_parameters", {}),
                    "insights": ai_response.get("insights", []),
                    "recommendations": ai_response.get("recommendations", []),
                    "alerts": ai_response.get("alerts", []),
                    "processing_time": processing_time,
                    "tokens_used": 0  # Will be set by function calling
                }
                
            else:
                # Use regular AI for non-business queries
                system_prompt = self.build_system_prompt(context)
                
                response = await self.ai_client.chat.completions.create(
                    model="gpt-4-turbo-preview",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    max_tokens=2000,
                    temperature=0.4
                )
                
                # Calculate processing time
                processing_time = (datetime.now() - start_time).total_seconds()
                
                # Extract response content
                response_content = response.choices[0].message.content
                tokens_used = response.usage.total_tokens if response.usage else 0
                
                return {
                    "response": response_content,
                    "intent": "general_query",
                    "data_accessed": [],
                    "endpoints_used": [],
                    "processing_time": processing_time,
                    "tokens_used": tokens_used
                }
            
        except Exception as e:
            logger.error(f"Failed to process message with AI for {user_id}: {str(e)}")
            return {
                "response": "I apologize, but I'm having trouble processing your request right now. Please try again.",
                "error": str(e)
            }
    
    def build_system_prompt(self, context: MemoryContext) -> str:
        """Build comprehensive system prompt with all context variables"""
        try:
            context_dict = context.to_context_dict()
            
            prompt = f"""
You are a business AI assistant with complete access to the business owner's information and preferences.

CONTEXT VARIABLES:

SHORT MEMORY (Current conversation):
{json.dumps(context_dict.get('short_memory', {}), indent=2)}

LONG MEMORY (Historical summaries):
{json.dumps(context_dict.get('long_memory', []), indent=2)}

BUSINESS SETTINGS:
{json.dumps(context_dict.get('business_settings', {}), indent=2)}

OWNER PERSONALITY:
{json.dumps(context_dict.get('owner_personality', {}), indent=2)}

NOTES (Important patterns and preferences):
{json.dumps(context_dict.get('notes', {}), indent=2)}

BUSINESS HOURS:
{json.dumps(context_dict.get('business_hours', {}), indent=2)}

INSTRUCTIONS:
1. Use all context variables to provide personalized responses
2. Reference the owner's personality and communication style
3. Follow patterns learned in notes
4. Avoid confusion patterns mentioned in notes
5. Use business settings to prioritize information
6. You can add to notes for future reference
7. Access Laravel APIs based on owner's preferences
8. Respect business hours for non-urgent matters

NOTES MANAGEMENT:
- You can add new insights to notes
- You can update notes if contradicted by new information
- You can delete notes if owner explicitly asks
- BE CAREFUL not to damage existing saved notes when adding new ones
- Notes persist across memory reductions

COMMUNICATION STYLE:
- Match the owner's preferred communication style from personality profile
- Use their preferred response length and tone
- Provide data in their preferred format
- Include actionable recommendations based on business priorities

BUSINESS FOCUS:
- Prioritize key metrics from business settings
- Address urgent matters first
- Provide insights relevant to business priorities
- Learn from API usage patterns in business settings

Provide helpful, personalized business assistance based on all available context.
"""
            
            return prompt
            
        except Exception as e:
            logger.error(f"Failed to build system prompt: {str(e)}")
            return """
You are a helpful business AI assistant. Provide clear, actionable business insights and recommendations based on the user's queries.
"""
    
    async def get_conversation_summary(self, user_id: str, limit: int = 10) -> Dict[str, Any]:
        """Get recent conversation summary"""
        try:
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            # Get recent messages
            recent_messages = context.short_memory.current_conversation[-limit:] if context.short_memory.current_conversation else []
            
            # Get recent long memory summaries
            recent_summaries = context.long_memory[-5:] if context.long_memory else []
            
            return {
                "user_id": user_id,
                "recent_messages": [msg.dict() if hasattr(msg, 'dict') else msg for msg in recent_messages],
                "recent_summaries": [summary.dict() if hasattr(summary, 'dict') else summary for summary in recent_summaries],
                "message_count": context.short_memory.message_count,
                "last_activity": context.short_memory.last_activity,
                "business_priorities": context.business_settings.business_priorities,
                "communication_style": context.owner_personality.communication_style
            }
            
        except Exception as e:
            logger.error(f"Failed to get conversation summary for {user_id}: {str(e)}")
            return {
                "user_id": user_id,
                "error": str(e)
            }
    
    async def check_memory_status(self, user_id: str) -> Dict[str, Any]:
        """Check memory status and summarization needs"""
        try:
            # Get memory stats
            memory_stats = await self.memory_manager.get_memory_stats(user_id)
            
            # Check if summarization is needed
            needs_summarization = await self.memory_manager.should_summarize_memory(user_id)
            
            return {
                "memory_stats": memory_stats,
                "needs_summarization": needs_summarization,
                "summarization_threshold": self.memory_manager.summarization_threshold,
                "inactivity_threshold_minutes": self.inactivity_threshold / 60
            }
            
        except Exception as e:
            logger.error(f"Failed to check memory status for {user_id}: {str(e)}")
            return {
                "error": str(e)
            }
    
    async def force_memory_summarization(self, user_id: str) -> Dict[str, Any]:
        """Force memory summarization (for testing or manual triggers)"""
        try:
            await self.memory_manager.summarize_and_update_memory(user_id)
            
            return {
                "summarization_completed": True,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to force memory summarization for {user_id}: {str(e)}")
            return {
                "summarization_completed": False,
                "error": str(e)
            }
    
    async def optimize_memory(self, user_id: str) -> Dict[str, Any]:
        """Trigger manual memory optimization"""
        try:
            result = await self.memory_manager.manual_memory_optimization(user_id)
            
            return {
                "optimization_result": result.dict(),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to optimize memory for {user_id}: {str(e)}")
            return {
                "optimization_completed": False,
                "error": str(e)
            }
    
    async def handle_owner_feedback(
        self, 
        user_id: str, 
        original_query: str, 
        ai_response: str, 
        owner_feedback: str,
        endpoint_used: str
    ) -> Dict[str, Any]:
        """Handle owner feedback for confusion tracking and learning"""
        try:
            # Detect confusion from feedback
            confusion_pattern = await self.confusion_service.detect_confusion(
                user_id=user_id,
                original_query=original_query,
                ai_response=ai_response,
                owner_feedback=owner_feedback,
                endpoint_used=endpoint_used
            )
            
            if confusion_pattern:
                # Log the confusion for monitoring
                logger.info(f"Confusion detected for user {user_id}: {confusion_pattern.confusion_type.value}")
                
                return {
                    "confusion_detected": True,
                    "confusion_type": confusion_pattern.confusion_type.value,
                    "correct_expectation": confusion_pattern.correct_expectation,
                    "confidence_score": confusion_pattern.confidence_score,
                    "learning_applied": True,
                    "timestamp": confusion_pattern.timestamp.isoformat()
                }
            else:
                # Track as successful interaction
                await self.confusion_service.track_successful_interaction(
                    user_id=user_id,
                    query=original_query,
                    endpoint_used=endpoint_used,
                    owner_satisfaction=owner_feedback
                )
                
                return {
                    "confusion_detected": False,
                    "successful_interaction": True,
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Failed to handle owner feedback for {user_id}: {str(e)}")
            return {
                "confusion_detected": False,
                "error": str(e)
            }
    
    async def get_confusion_prevention_suggestions(self, user_id: str, query: str) -> Dict[str, Any]:
        """Get suggestions to prevent confusion based on learned patterns"""
        try:
            # Get prevention rules
            prevention_rules = await self.confusion_service.get_confusion_prevention_rules(user_id)
            
            # Get endpoint suggestions
            endpoint_suggestions = await self.laravel_functions.laravel_service.get_endpoint_suggestions(query, user_id)
            
            # Get confusion statistics
            confusion_stats = await self.confusion_service.get_confusion_statistics(user_id)
            
            return {
                "prevention_rules": prevention_rules,
                "endpoint_suggestions": endpoint_suggestions,
                "confusion_statistics": confusion_stats,
                "query_analyzed": query,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get confusion prevention suggestions for {user_id}: {str(e)}")
            return {
                "prevention_rules": [],
                "endpoint_suggestions": [],
                "confusion_statistics": {},
                "error": str(e)
            }
    
    async def check_business_hours_and_create_alerts(self, user_id: str, message_content: str) -> Dict[str, Any]:
        """Check business hours and create alerts if needed based on message content"""
        try:
            # Check current business hours status
            business_status = await self.business_hours_service.is_business_hours(user_id)
            
            # Check if message content indicates urgent business matters
            urgent_keywords = ["urgent", "emergency", "critical", "problem", "issue", "down", "broken", "failed"]
            alert_keywords = ["low inventory", "high sales", "new order", "customer complaint", "system alert"]
            
            alerts_created = []
            
            # Check for urgent matters
            if any(keyword in message_content.lower() for keyword in urgent_keywords):
                alert_result = await self.business_hours_service.create_business_alert(
                    user_id=user_id,
                    alert_type=NotificationType.SYSTEM_ALERT,
                    priority=NotificationPriority.URGENT,
                    title="Urgent Business Matter",
                    message=f"Urgent matter detected in conversation: {message_content[:200]}",
                    data={"original_message": message_content, "detected_at": datetime.now().isoformat()}
                )
                alerts_created.append(alert_result)
            
            # Check for business alerts
            elif any(keyword in message_content.lower() for keyword in alert_keywords):
                alert_result = await self.business_hours_service.create_business_alert(
                    user_id=user_id,
                    alert_type=NotificationType.SYSTEM_ALERT,
                    priority=NotificationPriority.MEDIUM,
                    title="Business Alert",
                    message=f"Business alert detected: {message_content[:200]}",
                    data={"original_message": message_content, "detected_at": datetime.now().isoformat()}
                )
                alerts_created.append(alert_result)
            
            return {
                "business_status": business_status,
                "alerts_created": alerts_created,
                "alert_count": len(alerts_created),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to check business hours and create alerts: {str(e)}")
            return {
                "business_status": {"status": "error", "error": str(e)},
                "alerts_created": [],
                "alert_count": 0,
                "error": str(e)
            }
    
    async def get_business_insights_with_timing(self, user_id: str) -> Dict[str, Any]:
        """Get business insights with timing context"""
        try:
            # Get business hours status
            business_status = await self.business_hours_service.is_business_hours(user_id)
            
            # Get business hours analytics
            hours_analytics = await self.business_hours_service.get_business_hours_analytics(user_id)
            
            # Get pending notifications
            pending_notifications = await self.business_hours_service.get_pending_notifications(user_id)
            
            # Generate timing-aware insights
            insights = []
            
            if business_status.get("is_business_hours"):
                insights.append("You're currently in business hours - perfect time for real-time analytics and immediate actions.")
                
                if business_status.get("minutes_until_close"):
                    minutes_left = business_status["minutes_until_close"]
                    if minutes_left < 60:
                        insights.append(f"Business closes in {minutes_left} minutes - consider handling urgent items now.")
                    elif minutes_left < 120:
                        insights.append(f"Business closes in {minutes_left//60} hours - good time for planning tasks.")
            else:
                insights.append("You're currently outside business hours - notifications will be scheduled for optimal delivery.")
                
                next_business_time = business_status.get("next_business_time")
                if next_business_time:
                    insights.append(f"Next business time: {next_business_time}")
            
            # Add analytics insights
            if hours_analytics.get("total_weekly_hours"):
                insights.append(f"You work {hours_analytics['total_weekly_hours']} hours per week across {hours_analytics['open_days_per_week']} days.")
            
            if pending_notifications:
                insights.append(f"You have {len(pending_notifications)} pending notifications scheduled.")
            
            return {
                "business_status": business_status,
                "hours_analytics": hours_analytics,
                "pending_notifications": pending_notifications,
                "insights": insights,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get business insights with timing: {str(e)}")
            return {
                "error": str(e),
                "insights": ["Unable to get business timing insights due to error."]
            }
    
    async def schedule_follow_up_notification(
        self, 
        user_id: str, 
        message_content: str, 
        ai_response: str
    ) -> Dict[str, Any]:
        """Schedule follow-up notification based on conversation context"""
        try:
            # Check if conversation suggests need for follow-up
            follow_up_keywords = ["follow up", "remind me", "check back", "later", "tomorrow", "next week"]
            
            if any(keyword in message_content.lower() or keyword in ai_response.lower() for keyword in follow_up_keywords):
                # Create follow-up notification
                follow_up_result = await self.business_hours_service.create_business_alert(
                    user_id=user_id,
                    alert_type=NotificationType.CUSTOM_REMINDER,
                    priority=NotificationPriority.LOW,
                    title="Follow-up Reminder",
                    message=f"Follow-up on conversation: {message_content[:100]}...",
                    data={
                        "original_message": message_content,
                        "ai_response": ai_response,
                        "conversation_timestamp": datetime.now().isoformat()
                    }
                )
                
                return {
                    "follow_up_scheduled": True,
                    "notification_result": follow_up_result,
                    "timestamp": datetime.now().isoformat()
                }
            
            return {
                "follow_up_scheduled": False,
                "reason": "No follow-up keywords detected",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to schedule follow-up notification: {str(e)}")
            return {
                "follow_up_scheduled": False,
                "error": str(e)
            }