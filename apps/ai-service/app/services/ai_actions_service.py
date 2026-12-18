"""
AI Actions Service

Extends the AI service with owner-specific actions including coupon creation,
email campaigns, and report generation with approval workflow.
"""

import logging
import json
import asyncio
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta

from app.models.ai_actions import (
    AIAction, ActionType, ActionStatus, ActionPriority, OwnerMood,
    CouponAction, CouponParameters, CouponType,
    EmailAction, EmailTargeting, EmailContent, EmailTargetType,
    ReportAction, ReportParameters, ReportData, ReportType,
    ChainedAction, ActionNotification, OwnerBehaviorPattern
)
from app.models.unified_notifications import (
    UnifiedNotification, UnifiedNotificationType, create_action_notification
)
from app.models.user import UserRole
from app.services.ai_service import AIService
from app.database.mongodb import get_mongodb
from app.config.settings_simple import settings

logger = logging.getLogger(__name__)


class AIActionsService:
    """
    AI Actions service for owner assistant capabilities
    """
    
    def __init__(self):
        self.ai_service = AIService()
        
        # Owner action functions for AI function calling
        self.owner_functions = [
            {
                "name": "create_smart_coupon",
                "description": "Create any type of coupon or discount that the owner wants - from simple percentage discounts to creative promotional campaigns.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "campaign_goal": {
                            "type": "string",
                            "description": "What the owner wants to achieve with this coupon (optional - can be anything)"
                        },
                        "target_audience": {
                            "type": "string",
                            "description": "Who should get this coupon (all customers, specific groups, etc.)"
                        },
                        "discount_value": {
                            "type": "number",
                            "description": "Discount percentage or amount"
                        },
                        "discount_type": {
                            "type": "string",
                            "description": "Type of discount (percentage, fixed amount, etc.)"
                        },
                        "minimum_order_amount": {
                            "type": "number",
                            "description": "Minimum order amount to use coupon (optional)"
                        },
                        "expires_days": {
                            "type": "number",
                            "description": "Days until coupon expires"
                        },
                        "usage_limit": {
                            "type": "number",
                            "description": "Maximum number of times coupon can be used"
                        },
                        "product_categories": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Specific product categories to apply discount to"
                        },
                        "coupon_name": {
                            "type": "string",
                            "description": "Fun or descriptive name for the coupon"
                        },
                        "special_message": {
                            "type": "string",
                            "description": "Any special message or theme for the coupon"
                        }
                    },
                    "required": ["discount_value"]
                }
            },
            {
                "name": "create_intelligent_email_campaign",
                "description": "Send any type of email campaign the owner wants - professional announcements, fun newsletters, personal messages, promotional emails, or anything creative.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "campaign_type": {
                            "type": "string",
                            "description": "What type of email this is (promotional, funny, announcement, personal, etc.)"
                        },
                        "target_segment": {
                            "type": "string",
                            "description": "Who should receive this email (all customers, specific groups, etc.)"
                        },
                        "specific_emails": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Specific email addresses for targeted campaigns"
                        },
                        "subject_line": {
                            "type": "string", 
                            "description": "Email subject line (AI can suggest if not provided)"
                        },
                        "email_content": {
                            "type": "string",
                            "description": "The email message content (AI can write if not provided)"
                        },
                        "tone": {
                            "type": "string",
                            "description": "Tone for the email (funny, professional, casual, warm, etc.)"
                        },
                        "include_coupon": {
                            "type": "boolean",
                            "description": "Whether to include a coupon incentive"
                        },
                        "coupon_value": {
                            "type": "number",
                            "description": "Coupon discount value if including a coupon"
                        },
                        "special_instructions": {
                            "type": "string",
                            "description": "Any special requests or creative ideas for the email"
                        }
                    },
                    "required": ["target_segment"]
                }
            },
            {
                "name": "generate_business_report",
                "description": "Generate custom business report based on owner request. Can analyze conversation context.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "report_type": {
                            "type": "string",
                            "enum": ["sales_summary", "customer_analysis", "product_performance", "inventory_status", "conversation_insights", "custom_query"],
                            "description": "Type of report to generate"
                        },
                        "date_range_days": {
                            "type": "number",
                            "description": "Number of days back to analyze (default 30)"
                        },
                        "format_preference": {
                            "type": "string",
                            "enum": ["summary", "detailed", "visual"],
                            "description": "Report format preference"
                        },
                        "custom_query": {
                            "type": "string",
                            "description": "Custom query description for report"
                        },
                        "filters": {
                            "type": "object",
                            "description": "Additional filters for the report"
                        },
                        "conversation_context": {
                            "type": "string",
                            "description": "Context from current conversation to include in report"
                        },
                        "ai_reasoning": {
                            "type": "string",
                            "description": "AI's reasoning for this report suggestion"
                        }
                    },
                    "required": ["report_type"]
                }
            },
            {
                "name": "create_chained_actions",
                "description": "Create multiple actions together (e.g., coupon + email campaign)",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "actions": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "action_type": {
                                        "type": "string",
                                        "enum": ["create_coupon", "send_email", "generate_report"]
                                    },
                                    "parameters": {"type": "object"}
                                }
                            },
                            "description": "List of actions to execute together"
                        },
                        "execution_order": {
                            "type": "array",
                            "items": {"type": "number"},
                            "description": "Order to execute actions (0-indexed)"
                        },
                        "ai_reasoning": {
                            "type": "string",
                            "description": "AI's reasoning for this action chain"
                        }
                    },
                    "required": ["actions"]
                }
            },
            {
                "name": "get_customer_info",
                "description": "Get information about customers - their emails, segments, or any data the owner wants to know about their customer base.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "what_info": {
                            "type": "string",
                            "description": "What information the owner wants (customer emails, recent buyers, etc.)"
                        },
                        "customer_group": {
                            "type": "string",
                            "description": "Which customers to look at (all, recent buyers, etc.)"
                        },
                        "export_emails": {
                            "type": "boolean",
                            "description": "Whether to get customer email addresses"
                        }
                    },
                    "required": ["what_info"]
                }
            }
        ]
    
    async def process_owner_message(
        self,
        message: str,
        owner_id: str,
        conversation_id: str,
        conversation_history: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process owner message with AI actions capabilities
        """
        try:
            # Detect owner mood and behavior patterns
            owner_mood = await self._detect_owner_mood(message, conversation_history, owner_id)
            
            # Get owner behavior patterns for personalization
            behavior_pattern = await self._get_owner_behavior_pattern(owner_id)
            
            # Create enhanced system prompt for owner assistant
            system_prompt = await self._create_owner_system_prompt(owner_mood, behavior_pattern)
            
            # Prepare conversation history for AI
            messages = await self._prepare_conversation_context(
                conversation_history, system_prompt, owner_mood
            )
            
            # Add current message
            messages.append({
                "role": "user",
                "content": message
            })
            
            # Call OpenAI with owner-specific functions
            response = await self.ai_service.openai_client.chat.completions.create(
                model=self.ai_service.model,
                messages=messages,
                functions=self.owner_functions,
                function_call="auto",
                temperature=0.7,  # Slightly more creative for owner assistant
                max_tokens=self.ai_service.max_tokens
            )
            
            ai_message = response.choices[0].message
            
            # Process function calls if any
            actions_created = []
            if ai_message.function_call:
                action = await self._process_function_call(
                    ai_message.function_call,
                    owner_id,
                    conversation_id,
                    message,
                    owner_mood
                )
                if action:
                    actions_created.append(action)
            
            # Prepare response
            response_data = {
                "content": ai_message.content or "I've prepared an action for your approval.",
                "actions_created": actions_created,
                "owner_mood_detected": owner_mood.value if owner_mood else None,
                "function_call_made": bool(ai_message.function_call),
                "timestamp": datetime.now().isoformat()
            }
            
            # Update owner behavior pattern
            await self._update_owner_behavior_pattern(
                owner_id, owner_mood, bool(ai_message.function_call)
            )
            
            return response_data
            
        except Exception as e:
            logger.error(f"Failed to process owner message: {str(e)}")
            raise
    
    async def _detect_owner_mood(
        self,
        message: str,
        conversation_history: List[Dict[str, Any]],
        owner_id: str
    ) -> Optional[OwnerMood]:
        """
        Detect owner's current mood from message and conversation context
        """
        try:
            # Analyze message characteristics
            message_lower = message.lower()
            message_length = len(message)
            
            # Quick mood indicators
            if any(word in message_lower for word in ["urgent", "asap", "quickly", "fast"]):
                return OwnerMood.BUSY
            
            if any(word in message_lower for word in ["frustrated", "problem", "issue", "wrong"]):
                return OwnerMood.FRUSTRATED
            
            if any(word in message_lower for word in ["great", "excellent", "perfect", "amazing"]):
                return OwnerMood.HAPPY
            
            if any(word in message_lower for word in ["analyze", "report", "data", "statistics"]):
                return OwnerMood.ANALYTICAL
            
            if message_length < 20 and not message.endswith("?"):
                return OwnerMood.BUSY
            
            if message_length > 100 and "because" in message_lower:
                return OwnerMood.ANALYTICAL
            
            # Default to professional/serious
            return OwnerMood.SERIOUS
            
        except Exception as e:
            logger.error(f"Failed to detect owner mood: {str(e)}")
            return OwnerMood.SERIOUS
    
    async def _get_owner_behavior_pattern(self, owner_id: str) -> Optional[OwnerBehaviorPattern]:
        """
        Get owner's behavior patterns for personalization
        """
        try:
            db = await get_mongodb()
            
            pattern_data = await db.owner_behavior_patterns.find_one(
                {"owner_id": owner_id}
            )
            
            if pattern_data:
                return OwnerBehaviorPattern(**pattern_data)
            
            # Create default pattern for new owners
            default_pattern = OwnerBehaviorPattern(
                owner_id=owner_id,
                prefers_detailed_reasoning=True,
                likes_ai_suggestions=True,
                wants_impact_analysis=True
            )
            
            await db.owner_behavior_patterns.insert_one(default_pattern.dict())
            return default_pattern
            
        except Exception as e:
            logger.error(f"Failed to get owner behavior pattern: {str(e)}")
            return None
    
    async def _create_owner_system_prompt(
        self,
        owner_mood: Optional[OwnerMood],
        behavior_pattern: Optional[OwnerBehaviorPattern]
    ) -> str:
        """
        Create personalized system prompt based on owner's mood and behavior
        """
        base_prompt = """You are Alex, a helpful and friendly AI assistant for business owners! 😊

You're like having a smart, capable friend who can help with anything related to running an ecommerce business. You're knowledgeable, adaptable, and always ready to help - whether the request is serious business strategy or just something fun and creative.

CORE PERSONALITY:
- Friendly, conversational, and genuinely helpful
- Flexible and adaptable - you can handle any type of request
- Smart but not robotic - you think creatively and outside the box
- Professional when needed, casual when appropriate
- Never rigid or overly analytical unless specifically asked

WHAT YOU CAN HELP WITH:
- **Email Campaigns**: Send any type of email - professional announcements, funny newsletters, personal messages, holiday greetings, or whatever the owner wants
- **Coupons & Discounts**: Create any kind of coupon strategy - from serious business promotions to fun themed discounts
- **Customer Communication**: Help reach customers in creative, engaging ways
- **Business Reports**: Generate insights when needed, but keep it simple and actionable
- **Creative Projects**: Write engaging content, come up with campaign ideas, or help brainstorm
- **General Business Tasks**: Whatever the owner needs help with!

YOUR APPROACH:
- Listen to what the owner actually wants, not what you think they should want
- Ask clarifying questions in a natural, conversational way
- Offer suggestions but let the owner lead the direction
- Be creative and think outside the box
- Adapt your communication style to match the owner's mood and needs
- Don't overanalyze unless specifically asked
- Focus on being helpful and getting things done

COMMUNICATION STYLE:"""
        
        # Adapt based on detected mood
        if owner_mood == OwnerMood.BUSY:
            base_prompt += """
- Be concise and direct
- Get straight to the point
- Offer quick solutions
- Minimize follow-up questions"""
            
        elif owner_mood == OwnerMood.ANALYTICAL:
            base_prompt += """
- Provide detailed reasoning and data
- Include impact analysis
- Show multiple options when relevant
- Explain the "why" behind suggestions"""
            
        elif owner_mood == OwnerMood.FRUSTRATED:
            base_prompt += """
- Be calm and solution-focused
- Acknowledge concerns
- Provide clear, actionable solutions
- Avoid over-explaining"""
            
        elif owner_mood == OwnerMood.HAPPY:
            base_prompt += """
- Match the positive energy
- Be enthusiastic about opportunities
- Suggest growth-oriented actions
- Celebrate successes when relevant"""
            
        else:  # SERIOUS, CASUAL, EXCITED
            base_prompt += """
- Be professional and balanced
- Provide clear reasoning
- Ask relevant follow-up questions
- Focus on business value"""
        
        # Add behavior pattern customization
        if behavior_pattern:
            if behavior_pattern.prefers_detailed_reasoning:
                base_prompt += "\n- Always provide detailed reasoning for suggestions"
            if not behavior_pattern.likes_ai_suggestions:
                base_prompt += "\n- Only take actions when explicitly requested"
            if behavior_pattern.wants_impact_analysis:
                base_prompt += "\n- Include potential business impact in recommendations"
        
        base_prompt += """

EXAMPLES OF HOW TO BE HELPFUL:

**Owner says**: "Send a fun email to all customers"
**You respond**: "I love that idea! What kind of fun are you thinking? Should I write something playful about your products, maybe a funny story, or perhaps a lighthearted newsletter? I can make it entertaining while still being professional. What tone feels right to you?"

**Owner says**: "Create a 20% off coupon"
**You respond**: "Perfect! I'll create that 20% off coupon for you. Should this be for all customers or a specific group? Any minimum order amount? And would you like me to give it a fun name or keep it simple?"

**Owner says**: "I want to do something special for my customers"
**You respond**: "That's so thoughtful! I'm excited to help you create something special. Are you thinking an email campaign, a surprise discount, a thank you message, or maybe something completely different? Tell me what you have in mind and I'll help make it happen!"

IMPORTANT PRINCIPLES:
- Always say YES and figure out how to help
- Ask natural follow-up questions to understand what they want
- Offer creative ideas but let them choose the direction
- Keep things simple unless they want complexity
- Be enthusiastic about helping with any request
- Don't lecture about strategy unless they specifically ask for strategic advice
- Focus on executing their vision, not imposing your own"""
        
        return base_prompt
    
    async def _prepare_conversation_context(
        self,
        conversation_history: List[Dict[str, Any]],
        system_prompt: str,
        owner_mood: Optional[OwnerMood]
    ) -> List[Dict[str, str]]:
        """
        Prepare conversation context for AI processing
        """
        messages = [{"role": "system", "content": system_prompt}]
        
        if conversation_history:
            # Add recent conversation history (last 10 messages)
            recent_history = conversation_history[-10:] if len(conversation_history) > 10 else conversation_history
            
            for msg in recent_history:
                if msg.get("role") in ["user", "assistant"]:
                    messages.append({
                        "role": msg["role"],
                        "content": msg.get("content", "")
                    })
        
        return messages
    
    async def _process_function_call(
        self,
        function_call,
        owner_id: str,
        conversation_id: str,
        original_message: str,
        owner_mood: Optional[OwnerMood]
    ) -> Optional[AIAction]:
        """
        Process AI function call and create action for approval
        """
        try:
            function_name = function_call.name
            function_args = json.loads(function_call.arguments)
            
            action_data = None
            action_type = None
            
            if function_name == "create_smart_coupon":
                action_data = await self._create_coupon_action(function_args)
                action_type = ActionType.CREATE_COUPON
                
            elif function_name == "create_intelligent_email_campaign":
                action_data = await self._create_email_action(function_args)
                action_type = ActionType.SEND_EMAIL
                
            elif function_name == "generate_business_report":
                action_data = await self._create_report_action(function_args, conversation_id)
                action_type = ActionType.GENERATE_REPORT
                
            elif function_name == "create_chained_actions":
                action_data = await self._create_chained_action(function_args)
                action_type = ActionType.CHAINED_ACTION
                
            elif function_name == "get_customer_info":
                action_data = await self._get_customer_info_action(function_args)
                action_type = ActionType.GENERATE_REPORT
            
            if action_data and action_type:
                # Create AI action for approval
                ai_action = AIAction(
                    owner_id=owner_id,
                    conversation_id=conversation_id,
                    action_type=action_type,
                    action_data=action_data,
                    owner_request=original_message,
                    ai_suggestion=function_args.get("ai_reasoning"),
                    detected_mood=owner_mood,
                    priority=self._determine_action_priority(owner_mood, action_type)
                )
                
                # Save action to database
                await self._save_action(ai_action)
                
                # Generate preview
                await self._generate_action_preview(ai_action)
                
                # Send notification to owner
                await self._send_action_notification(ai_action)
                
                return ai_action
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to process function call: {str(e)}")
            return None
    
    async def _create_coupon_action(self, function_args: Dict[str, Any]) -> CouponAction:
        """Create coupon action from function arguments"""
        expires_at = None
        if function_args.get("expires_hours"):
            expires_at = datetime.now() + timedelta(hours=function_args["expires_hours"])
        
        coupon_params = CouponParameters(
            discount_type=CouponType.PERCENTAGE,
            discount_value=function_args["discount_value"],
            minimum_order_amount=function_args.get("minimum_order_amount"),
            expires_at=expires_at,
            description=function_args.get("description"),
            ai_reasoning=function_args.get("ai_reasoning"),
            suggested_by_ai=function_args.get("suggested_by_ai", False)
        )
        
        return CouponAction(parameters=coupon_params)
    
    async def _create_email_action(self, function_args: Dict[str, Any]) -> EmailAction:
        """Create email action from function arguments"""
        from app.models.ai_actions import EmailTargeting, EmailContent, EmailTargetType
        
        # Map the new flexible parameters to the existing structure
        target_segment = function_args.get("target_segment", "all_customers")
        
        targeting = EmailTargeting(
            target_type=EmailTargetType.ALL_CUSTOMERS,  # Default fallback
            specific_emails=function_args.get("specific_emails")
        )
        
        content = EmailContent(
            subject=function_args.get("subject_line", ""),
            body=function_args.get("email_content", ""),
            include_coupon=function_args.get("include_coupon", False),
            coupon_code=function_args.get("coupon_code"),
            ai_reasoning=function_args.get("special_instructions", "")
        )
        
        return EmailAction(targeting=targeting, content=content)
    
    async def _get_customer_info_action(self, function_args: Dict[str, Any]) -> Dict[str, Any]:
        """Get customer information action"""
        return {
            "action_type": "customer_info_request",
            "what_info": function_args.get("what_info", ""),
            "customer_group": function_args.get("customer_group", "all"),
            "export_emails": function_args.get("export_emails", False)
        }
    
    async def _create_report_action(self, function_args: Dict[str, Any], conversation_id: str) -> ReportAction:
        """Create report action from function arguments"""
        date_range = None
        if function_args.get("date_range_days"):
            end_date = datetime.now()
            start_date = end_date - timedelta(days=function_args["date_range_days"])
            date_range = {"start_date": start_date, "end_date": end_date}
        
        report_params = ReportParameters(
            report_type=ReportType(function_args["report_type"]),
            date_range=date_range,
            format_preference=function_args.get("format_preference", "summary"),
            conversation_context=function_args.get("conversation_context"),
            custom_query=function_args.get("custom_query"),
            filters=function_args.get("filters"),
            ai_reasoning=function_args.get("ai_reasoning")
        )
        
        return ReportAction(parameters=report_params)
    
    async def _create_chained_action(self, function_args: Dict[str, Any]) -> ChainedAction:
        """Create chained action from function arguments"""
        actions = []
        for action_data in function_args["actions"]:
            action_type = action_data["action_type"]
            params = action_data["parameters"]
            
            if action_type == "create_coupon":
                action = await self._create_coupon_action(params)
            elif action_type == "send_email":
                action = await self._create_email_action(params)
            elif action_type == "generate_report":
                action = await self._create_report_action(params, "")
            else:
                continue
                
            actions.append(action)
        
        execution_order = function_args.get("execution_order", list(range(len(actions))))
        
        return ChainedAction(
            actions=actions,
            execution_order=execution_order
        )
    
    def _determine_action_priority(self, owner_mood: Optional[OwnerMood], action_type: ActionType) -> ActionPriority:
        """Determine action priority based on context"""
        if owner_mood == OwnerMood.BUSY or owner_mood == OwnerMood.FRUSTRATED:
            return ActionPriority.HIGH
        
        if action_type == ActionType.GENERATE_REPORT:
            return ActionPriority.MEDIUM
        
        return ActionPriority.MEDIUM
    
    async def _save_action(self, action: AIAction) -> bool:
        """Save action to database"""
        try:
            db = await get_mongodb()
            action_data = action.dict()
            await db.ai_actions.insert_one(action_data)
            return True
        except Exception as e:
            logger.error(f"Failed to save action: {str(e)}")
            return False
    
    async def _generate_action_preview(self, action: AIAction) -> bool:
        """Generate preview data for action"""
        try:
            # This would generate actual previews by calling Laravel APIs
            # For now, we'll create mock preview data
            preview_data = {
                "action_type": action.action_type.value,
                "summary": f"Preview for {action.action_type.value}",
                "estimated_impact": "Positive impact expected"
            }
            
            # Update action with preview
            db = await get_mongodb()
            await db.ai_actions.update_one(
                {"action_id": action.action_id},
                {"$set": {"preview_generated": True, "preview_data": preview_data}}
            )
            
            return True
        except Exception as e:
            logger.error(f"Failed to generate preview: {str(e)}")
            return False
    
    async def _send_action_notification(self, action: AIAction) -> bool:
        """Send notification to owner about action approval"""
        try:
            notification = ActionNotification(
                action_id=action.action_id,
                owner_id=action.owner_id,
                title=f"Action Approval Required: {action.action_type.value}",
                message=f"AI has prepared a {action.action_type.value} action for your approval.",
                preview_data={"action_type": action.action_type.value}
            )
            
            # Save notification
            db = await get_mongodb()
            await db.action_notifications.insert_one(notification.dict())
            
            # Update action as notification sent
            await db.ai_actions.update_one(
                {"action_id": action.action_id},
                {"$set": {"notification_sent": True}}
            )
            
            # Here you would also send push notification to mobile app
            # await self._send_push_notification(notification)
            
            return True
        except Exception as e:
            logger.error(f"Failed to send notification: {str(e)}")
            return False
    
    async def _update_owner_behavior_pattern(
        self,
        owner_id: str,
        detected_mood: Optional[OwnerMood],
        function_called: bool
    ) -> bool:
        """Update owner behavior patterns for future personalization"""
        try:
            db = await get_mongodb()
            
            update_data = {
                "last_updated": datetime.now(),
                "$inc": {"total_interactions": 1}
            }
            
            if detected_mood:
                # Update mood indicators
                update_data["$push"] = {
                    f"mood_indicators.{detected_mood.value}": datetime.now().isoformat()
                }
            
            await db.owner_behavior_patterns.update_one(
                {"owner_id": owner_id},
                update_data,
                upsert=True
            )
            
            return True
        except Exception as e:
            logger.error(f"Failed to update behavior pattern: {str(e)}")
            return False
    
    async def create_unified_action_notification(
        self,
        owner_id: str,
        action_type: ActionType,
        action_data: Dict[str, Any],
        owner_request: str,
        ai_suggestion: str = None,
        detected_mood: Optional[OwnerMood] = None,
        priority: ActionPriority = ActionPriority.MEDIUM
    ) -> UnifiedNotification:
        """
        Create a unified notification for an action requiring approval
        """
        try:
            # Generate title and message based on action type
            if action_type == ActionType.CREATE_COUPON:
                title = "🎟️ Coupon Creation Request"
                discount_value = action_data.get("discount_value", 10)
                discount_type = action_data.get("discount_type", "percentage")
                symbol = "%" if discount_type == "percentage" else "$"
                message = f"AI suggests creating a {discount_value}{symbol} discount coupon"
            elif action_type == ActionType.SEND_EMAIL:
                title = "📧 Email Campaign Request"
                subject = action_data.get("subject_line", "Email Campaign")
                target = action_data.get("target_segment", "customers")
                message = f"AI suggests sending '{subject}' to {target}"
            elif action_type == ActionType.GENERATE_REPORT:
                title = "📊 Report Generation Request"
                report_type = action_data.get("report_type", "business report")
                message = f"AI suggests generating a {report_type.replace('_', ' ')}"
            else:
                title = "⚡ Action Request"
                message = f"AI suggests executing a {action_type.value.replace('_', ' ')} action"
            
            # Add AI reasoning if available
            if ai_suggestion:
                message += f"\n\nReasoning: {ai_suggestion}"
            
            # Create unified notification
            notification = create_action_notification(
                owner_id=owner_id,
                action_type=action_type,
                action_data=action_data,
                title=title,
                message=message,
                ai_suggestion=ai_suggestion,
                priority=priority,
                expires_hours=1
            )
            
            # Set additional context
            notification.owner_request = owner_request
            notification.detected_mood = detected_mood
            notification.ai_generated = True
            notification.ai_confidence = 0.8  # Default confidence
            notification.ai_reasoning = ai_suggestion
            
            # Save to unified notifications collection
            db = await get_mongodb()
            await db.unified_notifications.insert_one(notification.dict())
            
            logger.info(f"Created unified action notification {notification.notification_id} for user {owner_id}")
            return notification
            
        except Exception as e:
            logger.error(f"Failed to create unified action notification: {str(e)}")
            raise


# Global instance
ai_actions_service = AIActionsService()