"""
Business AI Service - Exclusive for Business Owners

This AI service is specifically designed for business owners using the Flutter mobile app.
It has full access to business analytics and administrative data.
"""

from openai import AsyncOpenAI
import json
import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

from app.config.settings_simple import settings
from app.models.conversation import MessageResponse, FunctionCall, ChatMessage, MessageRole, MessageType
from app.models.business import BusinessQuery, AnalyticsQueryType, TimeFrame
from app.services.business_intelligence import business_intelligence_service
from app.services.laravel_integration import laravel_client
from app.database.mongodb import save_business_query, save_conversation_message

logger = logging.getLogger(__name__)

class BusinessAIService:
    """
    AI service exclusively for business owners with full analytics access
    """
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
        self.max_tokens = settings.OPENAI_MAX_TOKENS
        self.temperature = settings.OPENAI_TEMPERATURE
        
        # Cart/Wishlist marketing function definitions
        self.business_functions = [
            {
                "name": "get_users_with_cart_wishlist",
                "description": "Get users who have items in cart and/or wishlist with product details, pricing, and quantities",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "include_cart": {"type": "boolean", "description": "Include users with cart items", "default": True},
                        "include_wishlist": {"type": "boolean", "description": "Include users with wishlist items", "default": True},
                        "min_cart_value": {"type": "number", "description": "Minimum cart value to include user"},
                        "max_users": {"type": "integer", "description": "Maximum number of users to return", "default": 100}
                    }
                }
            },
            {
                "name": "create_personalized_coupons",
                "description": "Create unique personalized coupons for each user in the system. IMPORTANT: This function ONLY creates coupons in the database and does NOT send any emails or notifications to users. To send the coupons to users via email, you MUST call send_coupon_emails() or send_email() as a separate function after creating the coupons.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_emails": {
                            "type": "array", 
                            "items": {"type": "string"}, 
                            "description": "List of user emails to create coupons for"
                        },
                        "discount_percent": {"type": "number", "description": "Discount percentage (e.g., 10 for 10%)", "default": 10},
                        "min_order_amount": {"type": "number", "description": "Minimum order amount to use coupon"},
                        "expires_hours": {"type": "integer", "description": "Hours until coupon expires", "default": 168},
                        "coupon_prefix": {"type": "string", "description": "Prefix for coupon codes", "default": "CART"}
                    },
                    "required": ["user_emails"]
                }
            },
            {
                "name": "send_email",
                "description": "Send a general email to a single user. Use this for simple emails without coupons or complex formatting.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "to": {"type": "string", "description": "Recipient email address"},
                        "subject": {"type": "string", "description": "Email subject line"},
                        "content": {"type": "string", "description": "Email content/body"},
                        "email_type": {"type": "string", "description": "Type of email (default: 'general')", "default": "general"}
                    },
                    "required": ["to", "subject", "content"]
                }
            },
            {
                "name": "send_custom_email",
                "description": "Send fully customized email to any recipient with complete control over content, sender name, and formatting. Use this for complex emails with custom branding or specific messaging.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "to_email": {"type": "string", "description": "Recipient email address"},
                        "to_name": {"type": "string", "description": "Recipient name (optional)"},
                        "subject": {"type": "string", "description": "Email subject line"},
                        "message": {"type": "string", "description": "Email content/body"},
                        "from_name": {"type": "string", "description": "Sender name (optional)"}
                    },
                    "required": ["to_email", "subject", "message"]
                }
            },
            {
                "name": "send_coupon_emails",
                "description": "Send personalized coupon emails to users with their cart/wishlist details. IMPORTANT: Use this function to email coupons to users after creating them with create_personalized_coupons(). This function handles the actual email delivery to users.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "email_data": {
                            "type": "array",
                            "description": "Array of user email data with coupons",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "email": {"type": "string", "description": "User email address"},
                                    "coupon_code": {"type": "string", "description": "Unique coupon code for user"},
                                    "name": {"type": "string", "description": "User name"},
                                    "cart_items": {
                                        "type": "array", 
                                        "description": "User's cart items",
                                        "items": {"type": "object"}
                                    },
                                    "wishlist_items": {
                                        "type": "array", 
                                        "description": "User's wishlist items",
                                        "items": {"type": "object"}
                                    },
                                    "discount_percent": {"type": "number", "description": "Coupon discount percentage"}
                                }
                            }
                        },
                        "subject_template": {"type": "string", "description": "Email subject template", "default": "Special offer for your cart items!"},
                        "custom_message": {"type": "string", "description": "Custom message to include in email"}
                    },
                    "required": ["email_data"]
                }
            }
        ]
    
    async def process_business_query(
        self, 
        owner_id: str, 
        message: str, 
        conversation_id: Optional[str] = None,
        admin_token: Optional[str] = None
    ) -> MessageResponse:
        """
        Process business owner query with full analytics access
        
        Args:
            owner_id: Business owner user ID
            message: Business query message
            conversation_id: Conversation identifier
            
        Returns:
            MessageResponse: AI response with business insights
        """
        start_time = datetime.now()
        
        # Store admin token for use in Laravel API calls
        self._current_admin_token = admin_token
        
        try:
            # CRITICAL FIX: Get or create active conversation instead of always creating new one
            if not conversation_id:
                from app.database.mongodb import get_or_create_active_conversation
                conversation_id = await get_or_create_active_conversation(owner_id)
                logger.info(f"Using active conversation_id: {conversation_id}")
            
            # CRITICAL FIX: Save user message to conversation before AI processing
            user_message = ChatMessage(
                role=MessageRole.USER,
                content=message,
                timestamp=datetime.now(),
                function_calls=[],
                metadata={
                    "message_type": MessageType.BUSINESS_QUERY,
                    "conversation_id": conversation_id
                }
            )
            
            # Save user message to conversation
            user_saved = await save_conversation_message(
                user_id=owner_id,
                message=user_message,
                conversation_id=conversation_id
            )
            logger.info(f"User message saved: {user_saved} for conversation {conversation_id}")
            
            # Create business owner system prompt
            system_prompt = self._create_business_system_prompt()
            
            # Load conversation history if conversation_id is provided
            messages = [{"role": "system", "content": system_prompt}]
            
            if conversation_id:
                try:
                    # Get conversation history from database
                    from app.database.mongodb import get_mongodb
                    db = await get_mongodb()
                    
                    # Get conversation document with messages array
                    conversation = await db.conversations.find_one(
                        {"conversation_id": conversation_id}
                    )
                    
                    # If conversation not found, it means conversation_id is invalid or expired
                    if not conversation:
                        logger.warning(f"Conversation {conversation_id} not found, starting fresh conversation")
                        conversation_id = await get_or_create_active_conversation(owner_id)
                        conversation = await db.conversations.find_one(
                            {"conversation_id": conversation_id}
                        )
                    
                    if conversation and "messages" in conversation:
                        conversation_messages = conversation["messages"]
                        total_messages = len(conversation_messages)
                        logger.info(f"Loaded {total_messages} messages from conversation {conversation_id}")
                        
                        # Smart memory management
                        if total_messages > 20:
                            # Long conversation: Use summary + recent messages
                            summary = conversation.get("summary", "")
                            if summary:
                                # Add summary as context
                                messages.append({
                                    "role": "system", 
                                    "content": f"Previous conversation summary: {summary}"
                                })
                            
                            # Add last 10 messages
                            recent_messages = conversation_messages[-10:]
                            for msg in recent_messages:
                                if msg.get("role") in ["user", "assistant"] and msg.get("content"):
                                    messages.append({
                                        "role": msg["role"],
                                        "content": msg["content"]
                                    })
                            
                            # Check if we need to create/update summary
                            if total_messages % 15 == 0:  # Every 15 messages
                                await self._create_conversation_summary(db, conversation_id, conversation_messages)
                        
                        elif total_messages > 10:
                            # Medium conversation: Use last 10 messages
                            recent_messages = conversation_messages[-10:]
                            for msg in recent_messages:
                                if msg.get("role") in ["user", "assistant"] and msg.get("content"):
                                    messages.append({
                                        "role": msg["role"],
                                        "content": msg["content"]
                                    })
                        
                        else:
                            # Short conversation: Use all messages
                            for msg in conversation_messages:
                                if msg.get("role") in ["user", "assistant"] and msg.get("content"):
                                    messages.append({
                                        "role": msg["role"],
                                        "content": msg["content"]
                                    })
                        
                        logger.info(f"Using {len(messages)-1} messages as context (excluding system prompt)")
                    else:
                        logger.info(f"No conversation history found for {conversation_id}")
                            
                except Exception as e:
                    logger.warning(f"Failed to load conversation history: {str(e)}")
            
            # Add current user message
            messages.append({"role": "user", "content": message})
            
            # Call OpenAI with function calling
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                functions=self.business_functions,
                function_call="auto",
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            message_content = response.choices[0].message
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Handle function calls (support multiple function calls in sequence)
            all_function_calls = []
            current_messages = messages.copy()
            max_function_calls = 5  # Prevent infinite loops
            function_call_count = 0
            
            while message_content.function_call and function_call_count < max_function_calls:
                function_call_count += 1
                logger.info(f"Processing function call {function_call_count}: {message_content.function_call.name}")
                
                # Execute the function
                function_result = await self._execute_business_function(
                    message_content.function_call
                )
                
                # Debug: Log the function call details
                logger.info(f"Function result type: {type(function_result)}")
                logger.info(f"Function result content: {function_result}")
                
                try:
                    # Parse arguments safely
                    parsed_arguments = json.loads(message_content.function_call.arguments) if isinstance(message_content.function_call.arguments, str) else message_content.function_call.arguments
                    
                    function_call_obj = FunctionCall(
                        name=message_content.function_call.name,
                        arguments=parsed_arguments,
                        result=function_result
                    )
                except Exception as e:
                    logger.error(f"Failed to create FunctionCall object: {str(e)}")
                    # Create a minimal FunctionCall object
                    function_call_obj = FunctionCall(
                        name=str(message_content.function_call.name),
                        arguments={},
                        result=function_result,
                        error=str(e)
                    )
                
                all_function_calls.append(function_call_obj)
                
                # Add the function call and result to the conversation
                current_messages.append({
                    "role": "assistant",
                    "content": None,
                    "function_call": {
                        "name": message_content.function_call.name,
                        "arguments": message_content.function_call.arguments
                    }
                })
                
                current_messages.append({
                    "role": "function",
                    "name": message_content.function_call.name,
                    "content": json.dumps(function_result)
                })
                
                # Let the AI decide if it needs to make another function call
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=current_messages,
                    functions=self.business_functions,
                    function_call="auto",
                    max_tokens=self.max_tokens,
                    temperature=self.temperature
                )
                
                message_content = response.choices[0].message
                
                # If no more function calls, break the loop
                if not message_content.function_call:
                    break
            
            # Handle the case when function calls were made
            if all_function_calls:
                # Generate final response
                final_response = message_content.content or "Task completed successfully."
                
                ai_response = MessageResponse(
                    content=final_response,
                    message_id=conversation_id or f"biz_{datetime.now().timestamp()}",
                    processing_time=processing_time,
                    tokens_used=response.usage.total_tokens,
                    user_intent="business_analytics",
                    function_calls=all_function_calls,
                    timestamp=datetime.now(),
                    conversation_id=conversation_id
                )
                
                # CRITICAL FIX: Save AI response to conversation
                ai_message = ChatMessage(
                    role=MessageRole.ASSISTANT,
                    content=ai_response.content,
                    timestamp=datetime.now(),
                    function_calls=[call.dict() for call in all_function_calls] if all_function_calls else [],
                    metadata={
                        "message_type": MessageType.BUSINESS_QUERY,
                        "tokens_used": ai_response.tokens_used,
                        "processing_time": ai_response.processing_time,
                        "user_intent": ai_response.user_intent,
                        "function_results": [call.dict() for call in ai_response.function_calls] if ai_response.function_calls else []
                    }
                )
                
                ai_saved = await save_conversation_message(
                    user_id=owner_id,
                    message=ai_message,
                    conversation_id=conversation_id
                )
                logger.info(f"AI message saved: {ai_saved} for conversation {conversation_id}")
                
                return ai_response
            else:
                # Direct response without function call
                ai_response = MessageResponse(
                    content=message_content.content,
                    message_id=conversation_id or f"biz_{datetime.now().timestamp()}",
                    processing_time=processing_time,
                    tokens_used=response.usage.total_tokens,
                    user_intent="business_general",
                    timestamp=datetime.now(),
                    conversation_id=conversation_id
                )
                
                # CRITICAL FIX: Save AI response to conversation
                ai_message = ChatMessage(
                    role=MessageRole.ASSISTANT,
                    content=ai_response.content,
                    timestamp=datetime.now(),
                    function_calls=[],
                    metadata={
                        "message_type": MessageType.BUSINESS_QUERY,
                        "tokens_used": ai_response.tokens_used,
                        "processing_time": ai_response.processing_time,
                        "user_intent": ai_response.user_intent
                    }
                )
                
                ai_saved = await save_conversation_message(
                    user_id=owner_id,
                    message=ai_message,
                    conversation_id=conversation_id
                )
                logger.info(f"AI message saved: {ai_saved} for conversation {conversation_id}")
                
                return ai_response
                
        except Exception as e:
            logger.error(f"Business AI query processing failed: {str(e)}")
            return MessageResponse(
                content="I apologize, but I'm having trouble accessing your business data right now. Please try again in a moment.",
                message_id=conversation_id or f"error_{datetime.now().timestamp()}",
                processing_time=(datetime.now() - start_time).total_seconds(),
                tokens_used=0,
                user_intent="error",
                timestamp=datetime.now(),
                conversation_id=conversation_id
            )
    
    def _create_business_system_prompt(self) -> str:
        """Create system prompt for business owner AI"""
        return """You are an AI assistant for ecommerce business owners. 

You have access to tools for cart and wishlist marketing:
- Get users with cart/wishlist items
- Create personalized coupons (ONLY creates coupons, does NOT send emails)
- Send marketing emails (separate function for email delivery)

IMPORTANT: When a user asks you to create and send coupons, you must use TWO separate functions:
1. First use create_personalized_coupons() to create the coupons
2. Then use send_coupon_emails() or send_email() to send them to users

Answer the owner's questions directly and concisely. Use multiple tools when needed to complete the requested task. Do not provide unsolicited recommendations or analysis unless explicitly asked."""

    async def _execute_business_function(self, function_call) -> Dict[str, Any]:
        """Execute business function with full admin access"""
        function_name = function_call.name
        arguments = json.loads(function_call.arguments)
        
        try:
            if function_name == "get_users_with_cart_wishlist":
                return await self._get_users_with_cart_wishlist(arguments)
            
            elif function_name == "create_personalized_coupons":
                return await self._create_personalized_coupons(arguments)
            
            elif function_name == "send_email":
                return await self._send_email(arguments)
            
            elif function_name == "send_custom_email":
                return await self._send_custom_email(arguments)
            
            elif function_name == "send_coupon_emails":
                return await self._send_coupon_emails(arguments)
            
            else:
                return {"error": f"Unknown function: {function_name}"}
                
        except Exception as e:
            logger.error(f"Business function execution failed: {str(e)}")
            return {"error": str(e)}
    
    async def _get_users_with_cart_wishlist(self, args: Dict) -> Dict[str, Any]:
        """Get users who have items in cart and/or wishlist with product details, pricing, and quantities"""
        try:
            include_cart = args.get("include_cart", True)
            include_wishlist = args.get("include_wishlist", True)
            min_cart_value = args.get("min_cart_value", None)
            max_users = args.get("max_users", 100)
            
            users_data = []
            
            # Get users with cart items
            if include_cart:
                cart_users = await laravel_client.get_admin_users_with_cart(admin_token=self._current_admin_token)
                logger.info(f"Cart users response: {cart_users}")
                
                # Handle both success/data format and direct data format
                cart_data = []
                if cart_users.get("success") and cart_users.get("data"):
                    cart_data = cart_users["data"]
                elif cart_users.get("data"):
                    cart_data = cart_users["data"]
                elif isinstance(cart_users, list):
                    cart_data = cart_users
                
                for user in cart_data:
                    if min_cart_value is None or float(user.get("cart_total", 0)) >= min_cart_value:
                        user_data = {
                            "email": user.get("email"),
                            "name": user.get("name"),
                            "cart_items": user.get("cart_items", []),
                            "cart_total": user.get("cart_total", 0),
                            "wishlist_items": []
                        }
                        
                        # Get wishlist for this user if needed
                        if include_wishlist:
                            wishlist = await laravel_client.get_admin_user_wishlist(user.get("id"), admin_token=self._current_admin_token)
                            if wishlist.get("success") and wishlist.get("data"):
                                user_data["wishlist_items"] = wishlist["data"]
                            elif wishlist.get("data"):
                                user_data["wishlist_items"] = wishlist["data"]
                        
                        users_data.append(user_data)
            
            # Get users with wishlist items only (if not already included)
            elif include_wishlist:
                wishlist_users = await laravel_client.get_admin_users_with_wishlist(admin_token=self._current_admin_token)
                logger.info(f"Wishlist users response: {wishlist_users}")
                
                # Handle both success/data format and direct data format
                wishlist_data = []
                if wishlist_users.get("success") and wishlist_users.get("data"):
                    wishlist_data = wishlist_users["data"]
                elif wishlist_users.get("data"):
                    wishlist_data = wishlist_users["data"]
                elif isinstance(wishlist_users, list):
                    wishlist_data = wishlist_users
                
                for user in wishlist_data:
                    user_data = {
                        "email": user.get("email"),
                        "name": user.get("name"),
                        "cart_items": [],
                        "cart_total": 0,
                        "wishlist_items": user.get("wishlist_items", [])
                    }
                    users_data.append(user_data)
            
            # Limit results
            users_data = users_data[:max_users]
            
            return {
                "success": True,
                "data": users_data,
                "total_users": len(users_data),
                "filters_applied": {
                    "include_cart": include_cart,
                    "include_wishlist": include_wishlist,
                    "min_cart_value": min_cart_value,
                    "max_users": max_users
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to get users with cart/wishlist: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "data": []
            }
    
    async def _create_personalized_coupons(self, args: Dict) -> Dict[str, Any]:
        """Create unique personalized coupons for each user based on their cart/wishlist"""
        try:
            import random
            import string
            from datetime import datetime, timedelta
            
            user_emails = args.get("user_emails", [])
            discount_percent = args.get("discount_percent", 10)
            min_order_amount = args.get("min_order_amount", None)
            expires_hours = args.get("expires_hours", 168)
            coupon_prefix = args.get("coupon_prefix", "CART")
            
            created_coupons = []
            
            for email in user_emails:
                # Generate unique coupon code
                random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
                coupon_code = f"{coupon_prefix}{random_suffix}"
                
                # Calculate expiration date
                expires_at = datetime.now() + timedelta(hours=expires_hours)
                
                # Create coupon data
                coupon_data = {
                    "code": coupon_code,
                    "discount_type": "percentage",
                    "discount_amount": discount_percent,
                    "minimum_order_amount": min_order_amount or 0,
                    "usage_limit": 1,  # One-time use
                    "user_email": email,
                    "expires_at": expires_at.isoformat(),
                    "is_active": True,
                    "created_by": "ai_marketing_system"
                }
                
                # Create coupon via Laravel API
                result = await laravel_client.create_admin_coupon(coupon_data, admin_token=self._current_admin_token)
                
                print(f"🔍 COUPON DEBUG: Laravel call result: {result}")
                logger.info(f"🔍 COUPON DEBUG: Laravel call result: {result}")
                
                if result.get("success"):
                    # Use the actual coupon code returned by Laravel, not the generated one
                    actual_coupon_code = result.get("coupon_code", result.get("data", {}).get("code", coupon_code))
                    logger.info(f"DEBUG: Generated code: {coupon_code}, Laravel returned: {actual_coupon_code}")
                    logger.info(f"DEBUG: Full Laravel result: {result}")
                    created_coupons.append({
                        "email": email,
                        "coupon_code": actual_coupon_code,
                        "discount_percent": discount_percent,
                        "min_order_amount": min_order_amount or 0,
                        "expires_at": expires_at.isoformat(),
                        "created": True
                    })
                else:
                    created_coupons.append({
                        "email": email,
                        "coupon_code": coupon_code,
                        "error": result.get("error", "Failed to create coupon"),
                        "created": False
                    })
            
            success_count = len([c for c in created_coupons if c.get("created")])
            
            return {
                "success": True,
                "created_coupons": created_coupons,
                "total_requested": len(user_emails),
                "successfully_created": success_count,
                "failed_count": len(user_emails) - success_count,
                "coupon_details": {
                    "discount_percent": discount_percent,
                    "expires_hours": expires_hours,
                    "usage_limit": 1,
                    "coupon_prefix": coupon_prefix
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to create personalized coupons: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "created_coupons": []
            }
    
    async def _send_email(self, args: Dict) -> Dict[str, Any]:
        """Send a general email to a user"""
        try:
            to_email = args.get("to")
            subject = args.get("subject")
            content = args.get("content")
            email_type = args.get("email_type", "general")
            
            if not to_email or not subject or not content:
                return {
                    "success": False,
                    "error": "Missing required fields: to, subject, or content"
                }
            
            # Send email via Laravel API
            email_result = await laravel_client.send_admin_email({
                "to": to_email,
                "subject": subject,
                "content": content,
                "type": email_type
            }, admin_token=self._current_admin_token)
            
            if email_result.get("success"):
                return {
                    "success": True,
                    "message": "Email sent successfully",
                    "data": {
                        "to": to_email,
                        "subject": subject,
                        "email_type": email_type,
                        "sent_at": email_result.get("data", {}).get("sent_at"),
                        "email_id": email_result.get("data", {}).get("email_id")
                    }
                }
            else:
                return {
                    "success": False,
                    "error": email_result.get("error", "Failed to send email"),
                    "details": email_result
                }
                
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return {
                "success": False,
                "error": "Failed to send email",
                "details": str(e)
            }
    
    async def _send_custom_email(self, args: Dict) -> Dict[str, Any]:
        """Send fully custom email to any recipient"""
        try:
            to_email = args.get("to_email")
            to_name = args.get("to_name", "Valued Customer")
            subject = args.get("subject")
            message = args.get("message")
            from_name = args.get("from_name")
            
            if not to_email or not subject or not message:
                return {
                    "success": False,
                    "error": "Missing required fields: to_email, subject, or message"
                }
            
            # Send custom email via Laravel API
            email_data = {
                "to_email": to_email,
                "to_name": to_name,
                "subject": subject,
                "message": message
            }
            
            if from_name:
                email_data["from_name"] = from_name
            
            email_result = await laravel_client.send_custom_email(
                email_data, 
                admin_token=self._current_admin_token
            )
            
            # Laravel's send_custom_email returns: {"message": "Email sent successfully to ...", "recipient": "...", "subject": "..."}
            # It doesn't have a "success" field, but if there's a "message" field, it's successful
            if email_result.get("message") and "successfully" in email_result.get("message", ""):
                return {
                    "success": True,
                    "message": "Custom email sent successfully",
                    "data": {
                        "to_email": email_result.get("recipient", to_email),
                        "to_name": to_name,
                        "subject": email_result.get("subject", subject),
                        "from_name": from_name,
                        "sent_at": email_result.get("sent_at"),
                        "email_id": email_result.get("email_id")
                    }
                }
            else:
                return {
                    "success": False,
                    "error": email_result.get("error", "Failed to send custom email"),
                    "details": email_result
                }
                
        except Exception as e:
            logger.error(f"Failed to send custom email: {str(e)}")
            return {
                "success": False,
                "error": "Failed to send custom email",
                "details": str(e)
            }
    
    async def _send_coupon_emails(self, args: Dict) -> Dict[str, Any]:
        """Send personalized coupon emails to users with their cart/wishlist details"""
        try:
            email_data = args.get("email_data", [])
            subject_template = args.get("subject_template", "Special offer for your cart items!")
            custom_message = args.get("custom_message", None)
            
            sent_emails = []
            
            for user_data in email_data:
                email = user_data.get("email")
                coupon_code = user_data.get("coupon_code")
                
                if not email or not coupon_code:
                    sent_emails.append({
                        "email": email,
                        "sent": False,
                        "error": "Missing email or coupon code"
                    })
                    continue
                
                # Prepare email content
                email_content = self._generate_coupon_email_content(user_data, custom_message)
                
                # Get user_id for Laravel API (required field)
                user_id = user_data.get("user_id", 1)  # Default to admin user if not provided
                discount_amount = user_data.get("discount_amount", 10.0)
                discount_type = user_data.get("discount_type", "percentage")
                
                # Send email with coupon creation via Laravel API
                email_result = await laravel_client.send_admin_email({
                    "user_id": user_id,
                    "user_email": email,
                    "subject": subject_template,
                    "message": email_content,
                    "include_coupon": True,
                    "coupon_discount": discount_amount,
                    "coupon_type": discount_type
                }, admin_token=self._current_admin_token)
                
                # Extract coupon info from Laravel response
                created_coupon = email_result.get("coupon_created", {})
                actual_coupon_code = created_coupon.get("code", coupon_code)
                
                sent_emails.append({
                    "email": email,
                    "coupon_code": actual_coupon_code,
                    "sent": email_result.get("success", False),
                    "error": email_result.get("error") if not email_result.get("success") else None,
                    "coupon_created": created_coupon
                })
            
            success_count = len([e for e in sent_emails if e.get("sent")])
            
            return {
                "success": True,
                "sent_emails": sent_emails,
                "total_requested": len(email_data),
                "successfully_sent": success_count,
                "failed_count": len(email_data) - success_count
            }
            
        except Exception as e:
            logger.error(f"Failed to send coupon emails: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "sent_emails": []
            }
    
    def _generate_coupon_email_content(self, user_data: dict, custom_message: str = None) -> str:
        """Generate personalized email content for coupon emails"""
        name = user_data.get("name", "Valued Customer")
        coupon_code = user_data.get("coupon_code")
        discount_percent = user_data.get("discount_percent", 10)
        cart_items = user_data.get("cart_items", [])
        wishlist_items = user_data.get("wishlist_items", [])
        
        # Build email content
        content = f"""
        Dear {name},
        
        We noticed you have some great items in your cart and wishlist! 
        
        Here's a special {discount_percent}% discount just for you:
        
        **Coupon Code: {coupon_code}**
        
        """
        
        if cart_items:
            content += "\n**Items in your cart:**\n"
            for item in cart_items[:3]:  # Show top 3 items
                content += f"• {item.get('name', 'Product')} - ${item.get('price', '0.00')}\n"
        
        if wishlist_items:
            content += "\n**Items in your wishlist:**\n"
            for item in wishlist_items[:3]:  # Show top 3 items
                content += f"• {item.get('name', 'Product')} - ${item.get('price', '0.00')}\n"
        
        if custom_message:
            content += f"\n{custom_message}\n"
        
        content += """
        
        This offer expires soon, so don't miss out!
        
        Happy shopping!
        Your Store Team
        """
        
        return content
    
    async def _generate_business_response(
        self, 
        original_query: str, 
        function_result: Dict[str, Any], 
        conversation_history: List[Dict]
    ) -> str:
        """Generate final business response with function results"""
        
        # Add function result to conversation
        conversation_history.append({
            "role": "function", 
            "name": "business_data",
            "content": json.dumps(function_result)
        })
        
        conversation_history.append({
            "role": "user",
            "content": f"Based on the business data above, provide a comprehensive analysis and answer to: {original_query}"
        })
        
        # Generate final response
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=conversation_history,
            max_tokens=self.max_tokens,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    async def _create_conversation_summary(self, db, conversation_id: str, messages: List[Dict]) -> None:
        """Create or update conversation summary for long conversations"""
        try:
            # Get messages to summarize (exclude last 10 to keep them as recent context)
            messages_to_summarize = messages[:-10] if len(messages) > 10 else messages
            
            if not messages_to_summarize:
                return
            
            # Build conversation text for summarization
            conversation_text = ""
            for msg in messages_to_summarize:
                if msg.get("role") in ["user", "assistant"] and msg.get("content"):
                    role_name = "Business Owner" if msg["role"] == "user" else "AI Assistant"
                    conversation_text += f"{role_name}: {msg['content']}\n\n"
            
            # Create summary using OpenAI
            summary_prompt = f"""Summarize this business conversation between a business owner and AI assistant. Focus on:
1. Key business questions asked
2. Important data discussed (sales, customers, inventory)
3. Actions taken (coupons created, emails sent)
4. Ongoing business context

Conversation to summarize:
{conversation_text}

Provide a concise summary in 2-3 sentences that captures the essential business context."""

            summary_response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": summary_prompt}],
                max_tokens=300,
                temperature=0.3
            )
            
            summary = summary_response.choices[0].message.content
            
            # Update conversation with summary
            await db.conversations.update_one(
                {"conversation_id": conversation_id},
                {"$set": {"summary": summary, "last_summarized": datetime.now()}}
            )
            
            logger.info(f"Created summary for conversation {conversation_id}")
            
        except Exception as e:
            logger.error(f"Failed to create conversation summary: {str(e)}")
    
    async def analyze_customer_outreach_opportunities(self, owner_id: str, customers_data: Dict[str, Any]) -> Dict[str, Any]:
        """Use AI to analyze customers and suggest outreach opportunities"""
        try:
            prompt = f"""
            Analyze the following customer data for outreach opportunities:
            {json.dumps(customers_data, indent=2)}
            
            Provide analysis with:
            1. High-value customers who deserve VIP treatment
            2. At-risk customers who need re-engagement
            3. Recommended outreach actions
            4. Personalized message suggestions
            
            Return as JSON with structure:
            {{
                "high_value_customers": [...],
                "at_risk_customers": [...],
                "recommended_actions": [...],
                "insights": "..."
            }}
            """
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1500,
                temperature=0.7
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Failed to analyze customer outreach: {str(e)}")
            return {
                "high_value_customers": [],
                "at_risk_customers": [],
                "recommended_actions": [],
                "insights": "Analysis unavailable"
            }
    
    async def generate_marketing_content(self, prompt: str) -> Dict[str, str]:
        """Generate marketing content for email campaigns"""
        try:
            marketing_prompt = f"""
            Generate marketing email content based on:
            {prompt}
            
            Create compelling, professional content with:
            1. An engaging subject line (under 50 characters)
            2. Email body content (200-300 words)
            3. Clear call-to-action
            
            Return as JSON:
            {{
                "subject_line": "...",
                "email_content": "..."
            }}
            """
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": marketing_prompt}],
                max_tokens=800,
                temperature=0.8
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Failed to generate marketing content: {str(e)}")
            return {
                "subject_line": "Special Offer Just for You!",
                "email_content": "Thank you for being a valued customer. We have an exclusive offer waiting for you!"
            }
    
    async def generate_personalized_email(self, customer_data: Dict[str, Any], message_type: str) -> Dict[str, str]:
        """Generate personalized email content for individual customers"""
        try:
            personalization_prompt = f"""
            Generate a personalized email for this customer:
            Customer Data: {json.dumps(customer_data, indent=2)}
            Message Type: {message_type}
            
            Create a warm, personalized message that:
            1. Uses the customer's name
            2. References their purchase history if relevant
            3. Feels genuine and not automated
            4. Matches the message type purpose
            
            Return as JSON:
            {{
                "subject": "...",
                "content": "..."
            }}
            """
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": personalization_prompt}],
                max_tokens=600,
                temperature=0.8
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Failed to generate personalized email: {str(e)}")
            customer_name = customer_data.get("name", "Valued Customer")
            return {
                "subject": f"A special message for you, {customer_name}",
                "content": f"Hi {customer_name},\n\nThank you for being a valued customer. We appreciate your business and wanted to reach out with a personal message."
            }

# Global business AI service instance
business_ai_service = BusinessAIService()