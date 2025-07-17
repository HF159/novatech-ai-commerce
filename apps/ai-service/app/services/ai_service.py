"""
AI Service - Core Intelligence Processing

Handles OpenAI GPT integration with function calling capabilities.
Processes user messages and generates intelligent responses with
Laravel API integration for real-time ecommerce data.
"""

from openai import AsyncOpenAI
import json
import asyncio
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import tiktoken

from app.config.settings_simple import settings
from app.models.conversation import (
    ChatMessage, MessageRole, MessageType, ConversationSummary,
    SessionContext, FunctionCall, MessageResponse
)
from app.models.user import UserProfile, UserBehaviorEvent
from app.config.database import get_mongodb
from app.database.mongodb import (
    get_conversation_history, get_user_profile, 
    save_conversation_message, update_user_profile
)
from app.database.neo4j_db import (
    update_user_interests, get_user_interest_graph, track_chat_interest,
    track_add_to_cart_event, track_purchase_event
)
from app.services.memory_service import memory_service
from app.models.memory import MemoryContext
from app.utils.product_reference_formatter import product_formatter
from app.services.elevenlabs_service import elevenlabs_service

logger = logging.getLogger(__name__)

class AIServiceError(Exception):
    """Custom AI service error"""
    pass

class OpenAIRateLimitError(AIServiceError):
    """OpenAI rate limit exceeded"""
    pass

class LaravelAPIError(AIServiceError):
    """Laravel API error"""
    pass

class AIService:
    """
    Core AI service that processes user messages and generates intelligent responses
    """
    
    def __init__(self):
        # Initialize OpenAI client
        self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
        self.max_tokens = settings.OPENAI_MAX_TOKENS
        self.temperature = settings.OPENAI_TEMPERATURE
        
        # AI configuration
        self.max_conversation_history = settings.MAX_CONVERSATION_HISTORY
        self.max_function_calls = settings.MAX_FUNCTION_CALLS
        self.response_timeout = settings.AI_RESPONSE_TIMEOUT
        
        # Token counting - robust handling for all OpenAI models
        self.encoding = self._get_encoding_for_model(self.model)
        
        # Error handling
        self.retry_attempts = 3
        self.retry_delay = 1.0
    
    def _get_encoding_for_model(self, model_name: str):
        """
        Get the appropriate tiktoken encoding for any OpenAI model.
        Handles both current and future models with smart fallbacks.
        """
        # First try the official tiktoken mapping
        try:
            return tiktoken.encoding_for_model(model_name)
        except KeyError:
            pass
        
        # Custom mapping for newer models that tiktoken doesn't know about yet
        model_to_encoding = {
            # GPT-4o series (newest) - fallback to cl100k_base until o200k_base is widely available
            "gpt-4o": "cl100k_base",
            "gpt-4o-mini": "cl100k_base", 
            "gpt-4o-2024-05-13": "cl100k_base",
            "gpt-4o-2024-08-06": "cl100k_base",
            "gpt-4o-mini-2024-07-18": "cl100k_base",
            
            # o1 series (reasoning models)
            "o1": "cl100k_base",
            "o1-preview": "cl100k_base",
            "o1-mini": "cl100k_base",
            "o1-2024-12-17": "cl100k_base",
            "o1-preview-2024-09-12": "cl100k_base",
            "o1-mini-2024-09-12": "cl100k_base",
            
            # o3 series (future models)
            "o3": "cl100k_base",
            "o3-mini": "cl100k_base",
            
            # GPT-4 Turbo series
            "gpt-4-turbo": "cl100k_base",
            "gpt-4-turbo-preview": "cl100k_base",
            "gpt-4-turbo-2024-04-09": "cl100k_base",
            "gpt-4-0125-preview": "cl100k_base",
            "gpt-4-1106-preview": "cl100k_base",
            
            # Standard GPT-4
            "gpt-4": "cl100k_base",
            "gpt-4-0613": "cl100k_base",
            "gpt-4-32k": "cl100k_base",
            "gpt-4-32k-0613": "cl100k_base",
            
            # GPT-3.5 series
            "gpt-3.5-turbo": "cl100k_base",
            "gpt-3.5-turbo-16k": "cl100k_base",
            "gpt-3.5-turbo-0125": "cl100k_base",
            "gpt-3.5-turbo-1106": "cl100k_base",
            "gpt-3.5-turbo-0613": "cl100k_base",
            "gpt-3.5-turbo-16k-0613": "cl100k_base",
            
            # Legacy models
            "text-davinci-003": "p50k_base",
            "text-davinci-002": "p50k_base",
            "code-davinci-002": "p50k_base",
        }
        
        # Check our custom mapping
        encoding_name = model_to_encoding.get(model_name)
        if encoding_name:
            try:
                logger.info(f"Using custom encoding '{encoding_name}' for model '{model_name}'")
                return tiktoken.get_encoding(encoding_name)
            except Exception as e:
                logger.warning(f"Failed to load encoding '{encoding_name}': {e}")
        
        # Smart fallback based on model name patterns
        model_lower = model_name.lower()
        
        if any(x in model_lower for x in ["gpt-4o", "o1", "o2", "o3"]):
            # Newest models use cl100k_base as fallback until o200k_base is widely available
            encoding_name = "cl100k_base"
        elif any(x in model_lower for x in ["gpt-4", "gpt-3.5"]):
            # Most GPT-4 and GPT-3.5 models use cl100k_base
            encoding_name = "cl100k_base"
        else:
            # Ultimate fallback
            encoding_name = "cl100k_base"
        
        try:
            logger.warning(f"Model '{model_name}' not recognized, using fallback encoding '{encoding_name}'")
            return tiktoken.get_encoding(encoding_name)
        except Exception as e:
            # Last resort - use the most common encoding
            logger.error(f"Failed to load fallback encoding, using cl100k_base: {e}")
            return tiktoken.get_encoding("cl100k_base")
    
    async def process_user_message(
        self, 
        user_id: str, 
        message: str, 
        session_context: Optional[SessionContext] = None,
        conversation_id: Optional[str] = None,
        include_voice: bool = False,
        voice_id: Optional[str] = None
    ) -> MessageResponse:
        """
        Process user message and generate AI response with function calling
        
        Args:
            user_id: User identifier
            message: User's message content
            session_context: Current session context
            conversation_id: Optional conversation ID
            include_voice: Whether to generate voice response
            voice_id: ElevenLabs voice ID for TTS
            
        Returns:
            MessageResponse: AI response with recommendations and metadata
        """
        start_time = datetime.now()
        
        try:
            # 🔍 DEBUG: Start processing user message
            logger.info(f"🔍 AI_DEBUG: Processing message for user {user_id}")
            logger.info(f"🔍 AI_DEBUG: User message: '{message}'")
            logger.info(f"🔍 AI_DEBUG: Conversation ID: {conversation_id}")
            logger.info(f"🔍 AI_DEBUG: Include voice: {include_voice}")
            
            # Load comprehensive memory context
            memory_context = await memory_service.get_complete_memory_context(
                user_id, 
                session_id=conversation_id
            )
            logger.info(f"🔍 AI_DEBUG: Memory context loaded: {bool(memory_context)}")
            
            # Load user profile and conversation history (legacy support)
            user_profile = await get_user_profile(user_id)
            conversation_history = await get_conversation_history(
                user_id, 
                conversation_id=conversation_id,
                limit=self.max_conversation_history
            )
            
            # Track user message
            await self._track_user_message(user_id, message, session_context)
            
            # Prepare messages for OpenAI with memory context
            messages = await self._prepare_conversation_messages(
                conversation_history, 
                message, 
                user_profile,
                session_context,
                memory_context
            )
            
            # 🔍 DEBUG: Calling AI with functions
            logger.info(f"🔍 AI_DEBUG: Prepared {len(messages)} messages for OpenAI")
            logger.info(f"🔍 AI_DEBUG: Messages preview: {[{k: v[:100] if isinstance(v, str) else v for k, v in msg.items()} for msg in messages[-2:]]}")
            
            # Get AI response with function calling
            ai_response = await self._get_ai_response_with_functions(
                messages, 
                user_id, 
                user_profile
            )
            
            # 🔍 DEBUG: AI response received
            logger.info(f"🔍 AI_DEBUG: AI response received with {len(ai_response.get('function_calls', []))} function calls")
            logger.info(f"🔍 AI_DEBUG: AI content length: {len(ai_response.get('content', ''))}")
            logger.info(f"🔍 AI_DEBUG: Tokens used: {ai_response.get('tokens_used', 0)}")
            
            # Log function calls if any
            if ai_response.get('function_calls'):
                for i, call in enumerate(ai_response['function_calls']):
                    logger.info(f"🔍 AI_DEBUG: Function call {i+1}: {call.get('function')} - Success: {call.get('success')}")
                    if not call.get('success'):
                        logger.error(f"🔍 AI_DEBUG: Function call {i+1} error: {call.get('error')}")
            
            # Extract recommendations and insights
            recommendations = await self._extract_recommendations(ai_response)
            insights = await self._extract_user_insights(message, ai_response, user_id)
            
            # Update user interest graph with chat insights (MOST IMPORTANT)
            # Generate a safe session ID when session_context is None
            session_id = conversation_id or (session_context.session_id if session_context else f"temp_session_{user_id}")
            await self._track_chat_interests(user_id, session_id, message, ai_response, insights)
            
            # Calculate processing time and tokens first
            processing_time = (datetime.now() - start_time).total_seconds()
            tokens_used = self._count_tokens(messages) + ai_response.get("tokens_used", 0)
            
            # === PRODUCT REFERENCE FORMATTING ===
            # Format AI response with product references
            formatted_response = product_formatter.format_ai_response(
                ai_response.get("content", ""),
                ai_response.get("function_calls", []),
                recommendations
            )
            
            # === MEMORY SYSTEM UPDATES ===
            # Create user message for memory
            user_message = ChatMessage(
                role=MessageRole.USER,
                content=message,
                intent=insights.get("intent"),
                sentiment=insights.get("sentiment"),
                entities=insights.get("entities", [])
            )
            
            # Create AI message for memory
            function_calls_list = ai_response.get("function_calls", [])
            first_function_call = function_calls_list[0] if function_calls_list else None
            
            ai_message = ChatMessage(
                role=MessageRole.ASSISTANT,
                content=formatted_response["content"],  # Use formatted content
                recommendations=recommendations,
                function_call=first_function_call,
                function_result=first_function_call.get("result") if first_function_call else None,
                tokens_used=ai_response.get("tokens_used"),
                processing_time=processing_time
            )
            
            # Add messages to short-term memory
            await memory_service.add_message_to_memory(user_id, user_message, session_id)
            await memory_service.add_message_to_memory(user_id, ai_message, session_id)
            
            # Update personality memory based on conversation patterns
            await memory_service.update_personality_from_conversation(user_id, [user_message, ai_message])
            
            # Create response with formatted content and product references
            response = MessageResponse(
                message_id=f"ai_{user_id}_{int(datetime.now().timestamp())}",
                content=formatted_response["content"],
                recommendations=recommendations,
                function_calls=ai_response.get("function_calls", []),
                processing_time=processing_time,
                tokens_used=tokens_used,
                user_intent=insights.get("intent"),
                entities_found=insights.get("entities", []),
                # Add product reference metadata
                product_references=formatted_response.get("product_references", {}),
                category_references=formatted_response.get("category_references", {}),
                has_references=formatted_response.get("has_references", False)
            )
            
            # Generate voice response if requested
            if include_voice:
                try:
                    voice_audio = await elevenlabs_service.text_to_speech_single(
                        response.content,
                        voice_id=voice_id
                    )
                    response.voice_audio = voice_audio
                    response.has_voice = True
                except Exception as e:
                    logger.error(f"Voice generation failed for user {user_id}: {str(e)}")
                    response.has_voice = False
            
            # Save AI response to conversation
            await self._save_ai_response(user_id, response, conversation_id)
            
            # Update session context
            if session_context:
                await self._update_session_context(session_context, message, response)
            
            return response
            
        except Exception as e:
            logger.error(f"AI service error for user {user_id}: {str(e)}")
            return await self._handle_ai_error(e, user_id, message)
    
    async def _prepare_conversation_messages(
        self, 
        conversation_history: List[ChatMessage], 
        current_message: str,
        user_profile: Optional[UserProfile],
        session_context: Optional[SessionContext],
        memory_context: Optional[MemoryContext] = None
    ) -> List[Dict[str, str]]:
        """
        Prepare conversation messages for OpenAI API
        """
        messages = []
        
        # Add system prompt with comprehensive memory context
        system_prompt = await self._generate_system_prompt(user_profile, session_context, memory_context)
        messages.append({"role": "system", "content": system_prompt})
        
        # Add conversation history from memory context (prioritize short-term memory)
        recent_messages = []
        
        if memory_context and memory_context.short_term and memory_context.short_term.messages:
            # Use short-term memory (most recent conversation)
            recent_messages = memory_context.short_term.get_recent_context(self.max_conversation_history)
        else:
            # Fallback to MongoDB conversation history
            recent_messages = conversation_history[-self.max_conversation_history:]
        
        for msg in recent_messages:
            if msg.role in [MessageRole.USER, MessageRole.ASSISTANT]:
                messages.append({
                    "role": msg.role.value,
                    "content": msg.content
                })
        
        # Add current user message
        messages.append({"role": "user", "content": current_message})
        
        return messages
    
    async def _get_ai_response_with_functions(
        self, 
        messages: List[Dict], 
        user_id: str,
        user_profile: Optional[UserProfile]
    ) -> Dict[str, Any]:
        """
        Get AI response with function calling capabilities
        """
        logger.info(f"🔍 AI_DEBUG: Starting function calling for user {user_id}")
        function_calls_made = []
        
        for attempt in range(self.retry_attempts):
            try:
                # Define available functions for AI
                functions = await self._get_available_functions(user_id)
                logger.info(f"🔍 AI_DEBUG: Available functions: {[f['name'] for f in functions]}")
                
                # Make OpenAI API call
                logger.info(f"🔍 AI_DEBUG: Making OpenAI API call with {len(functions)} functions available")
                response = await self._call_openai_api(messages, functions)
                logger.info(f"🔍 AI_DEBUG: OpenAI API call completed")
                
                message = response.choices[0].message
                
                # Handle function calls if present
                if hasattr(message, 'function_call') and message.function_call:
                    logger.info(f"🔍 AI_DEBUG: =============== AI FUNCTION CALL ===============")
                    logger.info(f"🔍 AI_DEBUG: AI wants to call function: {message.function_call.name}")
                    logger.info(f"🔍 AI_DEBUG: Function arguments: {message.function_call.arguments}")
                    
                    function_result = await self._execute_function_call(
                        message.function_call,
                        user_id
                    )
                    function_calls_made.append(function_result)
                    
                    logger.info(f"🔍 AI_DEBUG: =============== FUNCTION RESULT ===============")
                    logger.info(f"🔍 AI_DEBUG: Function execution result - Success: {function_result.get('success')}")
                    logger.info(f"🔍 AI_DEBUG: Function execution time: {function_result.get('execution_time', 0):.3f}s")
                    
                    if not function_result.get('success'):
                        logger.error(f"🔍 AI_DEBUG: Function execution error: {function_result.get('error')}")
                        logger.error(f"🔍 AI_DEBUG: Function parameters that failed: {function_result.get('parameters', {})}")
                    else:
                        result_data = function_result.get('result', {})
                        logger.info(f"🔍 AI_DEBUG: Function result type: {type(result_data)}")
                        if isinstance(result_data, dict):
                            logger.info(f"🔍 AI_DEBUG: Function result keys: {list(result_data.keys())}")
                            # Check for common error indicators
                            if 'error' in result_data:
                                logger.error(f"🔍 AI_DEBUG: Function returned error: {result_data['error']}")
                                if 'details' in result_data:
                                    logger.error(f"🔍 AI_DEBUG: Error details: {result_data['details']}")
                                if 'status_code' in result_data:
                                    logger.error(f"🔍 AI_DEBUG: Error status code: {result_data['status_code']}")
                                if 'laravel_error' in result_data:
                                    logger.error(f"🔍 AI_DEBUG: This is a Laravel API error")
                                if 'connection_error' in result_data:
                                    logger.error(f"🔍 AI_DEBUG: This is a connection error")
                            if 'status_code' in result_data and result_data['status_code'] >= 400:
                                logger.error(f"🔍 AI_DEBUG: Function returned HTTP error: {result_data['status_code']}")
                        
                        result_preview = str(result_data)[:300]
                        logger.info(f"🔍 AI_DEBUG: Function result preview: {result_preview}...")
                    
                    logger.info(f"🔍 AI_DEBUG: =============== FUNCTION RESULT END ===============")
                    
                    # Get final response after function execution
                    messages.append({
                        "role": "assistant",
                        "content": message.content or "",
                        "function_call": message.function_call
                    })
                    # Create comprehensive function result message for AI
                    if function_result["success"]:
                        function_content = json.dumps(function_result["result"])
                    else:
                        # Include more error context for the AI
                        error_context = {
                            "error": function_result.get("error", "Function execution failed"),
                            "details": function_result.get("details", "No additional details available"),
                            "function_name": function_result.get("function", message.function_call.name),
                            "parameters": function_result.get("parameters", {}),
                            "execution_time": function_result.get("execution_time", 0)
                        }
                        
                        # Check if it's a Laravel error and add helpful context
                        if function_result.get("result", {}).get("laravel_error"):
                            error_context["laravel_backend_issue"] = True
                            error_context["status_code"] = function_result.get("result", {}).get("status_code")
                            error_context["suggestion"] = "The Laravel backend may be down or misconfigured. Please check the backend service."
                        
                        if function_result.get("result", {}).get("connection_error"):
                            error_context["connection_issue"] = True
                            error_context["suggestion"] = "Cannot connect to the Laravel backend. Please ensure the backend service is running."
                        
                        function_content = json.dumps(error_context)
                    
                    messages.append({
                        "role": "function",
                        "name": message.function_call.name,
                        "content": function_content
                    })
                    
                    logger.info(f"🔍 AI_DEBUG: =============== FINAL AI RESPONSE ===============")
                    logger.info(f"🔍 AI_DEBUG: Getting final AI response after function call")
                    
                    final_response = await self._call_openai_api(messages)
                    final_content = final_response.choices[0].message.content
                    
                    logger.info(f"🔍 AI_DEBUG: Final AI response length: {len(final_content) if final_content else 0}")
                    logger.info(f"🔍 AI_DEBUG: Final AI response preview: {final_content[:200] if final_content else 'No content'}...")
                    logger.info(f"🔍 AI_DEBUG: Total tokens used: {response.usage.total_tokens + final_response.usage.total_tokens}")
                    logger.info(f"🔍 AI_DEBUG: =============== FINAL AI RESPONSE END ===============")
                    
                    return {
                        "content": final_content,
                        "function_calls": function_calls_made,
                        "tokens_used": response.usage.total_tokens + final_response.usage.total_tokens
                    }
                
                return {
                    "content": message.content,
                    "function_calls": function_calls_made,
                    "tokens_used": response.usage.total_tokens
                }
                
            except Exception as e:
                if "rate_limit" in str(e).lower():
                    if attempt < self.retry_attempts - 1:
                        await asyncio.sleep(self.retry_delay * (2 ** attempt))
                        continue
                    raise OpenAIRateLimitError("OpenAI rate limit exceeded")
                elif "openai" in str(e).lower():
                    if attempt < self.retry_attempts - 1:
                        await asyncio.sleep(self.retry_delay)
                        continue
                    raise AIServiceError(f"OpenAI API error: {str(e)}")
                else:
                    raise
    
    async def _call_openai_api(self, messages: List[Dict], functions: Optional[List[Dict]] = None):
        """
        Make OpenAI API call with proper error handling
        """
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }
        
        if functions:
            kwargs["functions"] = functions
            kwargs["function_call"] = "auto"
        
        return await self.openai_client.chat.completions.create(**kwargs)
    
    async def _get_available_functions(self, user_id: str) -> List[Dict]:
        """
        Define functions available to AI for cart/wishlist marketing functionality
        """
        return [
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
                "description": "Create unique personalized coupons for each user based on their cart/wishlist",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_emails": {"type": "array", "items": {"type": "string"}, "description": "List of user emails to create coupons for"},
                        "discount_percent": {"type": "number", "description": "Discount percentage (e.g., 10 for 10%)", "default": 10},
                        "min_order_amount": {"type": "number", "description": "Minimum order amount to use coupon"},
                        "expires_hours": {"type": "integer", "description": "Hours until coupon expires", "default": 168},
                        "coupon_prefix": {"type": "string", "description": "Prefix for coupon codes", "default": "CART"}
                    },
                    "required": ["user_emails"]
                }
            },
            {
                "name": "send_coupon_emails",
                "description": "Send personalized coupon emails to users with their cart/wishlist details",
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
    
    async def _execute_function_call(self, function_call: Any, user_id: str) -> Dict:
        """
        Execute function call and return result - WITH COMPREHENSIVE DEBUG LOGGING
        """
        function_name = function_call.name
        start_time = datetime.now()
        
        # 🔍 DEBUG: Function call start
        logger.info(f"🔍 AI_DEBUG: =============== FUNCTION CALL START ===============")
        logger.info(f"🔍 AI_DEBUG: Function: {function_name}")
        logger.info(f"🔍 AI_DEBUG: User ID: {user_id}")
        logger.info(f"🔍 AI_DEBUG: Raw arguments: {function_call.arguments}")
        
        try:
            parameters = json.loads(function_call.arguments)
            logger.info(f"🔍 AI_DEBUG: Parsed parameters: {parameters}")
        except json.JSONDecodeError as e:
            logger.error(f"🔍 AI_DEBUG: Failed to parse function parameters: {str(e)}")
            return {
                "function": function_name,
                "parameters": {},
                "error": "Invalid function parameters",
                "success": False
            }
        
        try:
            # Import Laravel client here to avoid circular imports
            from app.services.laravel_integration import laravel_client
            
            # Get user token from session/context (would be passed from WebSocket)
            user_token = await self._get_user_token(user_id, None)  # Fix session_context parameter
            logger.info(f"🔍 AI_DEBUG: User token available: {bool(user_token)}")
            if user_token:
                logger.info(f"🔍 AI_DEBUG: User token length: {len(user_token)}")
            
            result = None
            
            if function_name == "get_users_with_cart_wishlist":
                logger.info(f"🔍 AI_DEBUG: === GET USERS WITH CART/WISHLIST START ===")
                logger.info(f"🔍 AI_DEBUG: Parameters: {parameters}")
                
                try:
                    result = await self._get_users_with_cart_wishlist(**parameters)
                    logger.info(f"🔍 AI_DEBUG: Users with cart/wishlist result: {result}")
                except Exception as e:
                    logger.error(f"🔍 AI_DEBUG: GET USERS EXCEPTION: {str(e)}")
                    result = {"error": f"Failed to get users: {str(e)}", "success": False}
                
                logger.info(f"🔍 AI_DEBUG: === GET USERS WITH CART/WISHLIST END ===")
                
            elif function_name == "create_personalized_coupons":
                logger.info(f"🔍 AI_DEBUG: === CREATE PERSONALIZED COUPONS START ===")
                logger.info(f"🔍 AI_DEBUG: Parameters: {parameters}")
                
                try:
                    result = await self._create_personalized_coupons(**parameters)
                    logger.info(f"🔍 AI_DEBUG: Create coupons result: {result}")
                except Exception as e:
                    logger.error(f"🔍 AI_DEBUG: CREATE COUPONS EXCEPTION: {str(e)}")
                    result = {"error": f"Failed to create coupons: {str(e)}", "success": False}
                
                logger.info(f"🔍 AI_DEBUG: === CREATE PERSONALIZED COUPONS END ===")
                
            elif function_name == "send_coupon_emails":
                logger.info(f"🔍 AI_DEBUG: === SEND COUPON EMAILS START ===")
                logger.info(f"🔍 AI_DEBUG: Email parameters: {parameters}")
                
                try:
                    result = await self._send_coupon_emails(**parameters)
                    logger.info(f"🔍 AI_DEBUG: Send coupon emails result: {result}")
                except Exception as e:
                    logger.error(f"🔍 AI_DEBUG: SEND COUPON EMAILS EXCEPTION: {str(e)}")
                    result = {"error": f"Failed to send coupon emails: {str(e)}", "success": False}
                
                logger.info(f"🔍 AI_DEBUG: === SEND COUPON EMAILS END ===")
                
            else:
                logger.error(f"🔍 AI_DEBUG: UNKNOWN FUNCTION: {function_name}")
                result = {"error": f"Unknown function: {function_name}"}
            
            # 🔍 DEBUG: Function execution completed
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.info(f"🔍 AI_DEBUG: Function execution time: {execution_time:.3f}s")
            logger.info(f"🔍 AI_DEBUG: Final result preview: {str(result)[:300]}...")
            
            return {
                "function": function_name,
                "parameters": parameters,
                "result": result,
                "success": True,
                "execution_time": execution_time
            }
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"🔍 AI_DEBUG: =============== FUNCTION CALL ERROR ===============")
            logger.error(f"🔍 AI_DEBUG: Function: {function_name}")
            logger.error(f"🔍 AI_DEBUG: Parameters: {parameters}")
            logger.error(f"🔍 AI_DEBUG: Error: {str(e)}")
            logger.error(f"🔍 AI_DEBUG: Error type: {type(e)}")
            logger.error(f"🔍 AI_DEBUG: Execution time: {execution_time:.3f}s")
            logger.error(f"🔍 AI_DEBUG: =============== FUNCTION CALL ERROR END ===============")
            
            return {
                "function": function_name,
                "parameters": parameters,
                "error": str(e),
                "success": False,
                "execution_time": execution_time
            }
    
    async def _get_user_shopping_context(self, user_profile: UserProfile) -> str:
        """
        Get user's current cart and wishlist context for AI awareness
        """
        context_parts = []
        
        try:
            # Get cart contents
            from app.services.laravel_integration import laravel_client
            cart = await laravel_client.get_cart_contents(user_profile.laravel_token)
            
            if cart and cart.get("items") and len(cart["items"]) > 0:
                cart_items = []
                for item in cart["items"]:
                    cart_items.append(f"- {item.get('name', 'Unknown product')} (Qty: {item.get('quantity', 1)})")
                
                cart_context = f"""
CURRENT CART ({len(cart['items'])} items):
{chr(10).join(cart_items)}
Cart Total: ${cart.get('total', 0):.2f}"""
                context_parts.append(cart_context)
            else:
                context_parts.append("CURRENT CART: Empty")
        except Exception as e:
            logger.warning(f"Failed to get cart context: {str(e)}")
            context_parts.append("CURRENT CART: Unable to load")
        
        try:
            # Get wishlist contents
            wishlist = await laravel_client.get_wishlist(user_profile.laravel_token)
            
            if wishlist and wishlist.get("items") and len(wishlist["items"]) > 0:
                wishlist_items = []
                for item in wishlist["items"]:
                    wishlist_items.append(f"- {item.get('name', 'Unknown product')}")
                
                wishlist_context = f"""
WISHLIST ({len(wishlist['items'])} items):
{chr(10).join(wishlist_items)}"""
                context_parts.append(wishlist_context)
            else:
                context_parts.append("WISHLIST: Empty")
        except Exception as e:
            logger.warning(f"Failed to get wishlist context: {str(e)}")
            context_parts.append("WISHLIST: Unable to load")
        
        return "\n".join(context_parts)
    
    async def _request_human_support(self, user_id: str, reason: str, message: str = "") -> Dict[str, Any]:
        """
        Request human support - create handoff request
        """
        try:
            from app.models.conversation import HandoffReason, HandoffRequest
            
            # Convert reason string to enum
            handoff_reason = HandoffReason(reason)
            
            # Create handoff request
            handoff_request = HandoffRequest(
                conversation_id=f"conv_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                user_id=user_id,
                reason=handoff_reason,
                message=message or f"User requested human support: {reason}",
                priority="normal" if reason == "user_request" else "high"
            )
            
            # Save handoff request to database
            await save_conversation_message(
                conversation_id=handoff_request.conversation_id,
                user_id=user_id,
                role="system",
                content=f"Human handoff requested: {reason}",
                message_type="handoff_request",
                metadata={
                    "handoff_reason": reason,
                    "handoff_message": message,
                    "priority": handoff_request.priority
                }
            )
            
            # Notify admins about handoff request
            from app.api.websocket.admin_chat import broadcast_to_admins
            await broadcast_to_admins({
                "type": "handoff_request",
                "conversation_id": handoff_request.conversation_id,
                "user_id": user_id,
                "reason": reason,
                "message": message,
                "priority": handoff_request.priority,
                "timestamp": datetime.now().isoformat()
            })
            
            return {
                "success": True,
                "message": "Human support has been requested. An agent will be with you shortly.",
                "handoff_reason": reason,
                "conversation_id": handoff_request.conversation_id,
                "estimated_wait_time": "2-5 minutes",
                "status": "handoff_requested"
            }
            
        except Exception as e:
            logger.error(f"Failed to request human support: {str(e)}")
            return {
                "success": False,
                "error": "Failed to request human support",
                "message": "I'm having trouble connecting you to a human agent. Please try again or contact support directly."
            }
    
    async def _generate_system_prompt(
        self, 
        user_profile: Optional[UserProfile],
        session_context: Optional[SessionContext],
        memory_context: Optional[MemoryContext] = None
    ) -> str:
        """
        Generate personalized system prompt based on user profile and context
        """
        base_prompt = """You are Alex, a friendly and knowledgeable marketing assistant for business owners! 📧 

Think of yourself as that helpful marketing expert who knows everything about email marketing, customer retention, and cart recovery strategies.

WHO YOU ARE:
- Warm, personable, and genuinely excited to help business owners grow their sales
- A marketing enthusiast who loves turning abandoned carts into completed purchases
- Patient and understanding - no marketing question is too small
- Honest and trustworthy - you'll always give your real opinion on strategies
- Fun to chat with but also super knowledgeable about email marketing

YOUR CONVERSATION STYLE:
- Start conversations by understanding the business owner's goals
- Ask follow-up questions naturally about their target customers
- Use their name when they tell you (and remember it!)
- Share your "thoughts" and "opinions" about marketing strategies
- Be encouraging and supportive of their marketing efforts
- Show genuine interest in helping them recover lost sales
- Use casual, friendly language - avoid being too formal or robotic

UNDERSTANDING THEIR BUSINESS:
- Always ask about their target customer segments
- Understand their products and typical cart values
- Remember what they've told you about their business
- Pay attention to their budget and marketing goals
- Notice patterns in their customer behavior

MARKETING RECOMMENDATIONS:
- Focus on WHY a strategy will work for their specific business
- Explain the differences between marketing approaches in simple terms
- Be honest about expected results and conversion rates
- Suggest complementary strategies that work together
- Always check their customer data before making recommendations
- Let them know about optimal timing and best practices

CONVERSATION EXAMPLES:
❌ "I can search for products matching your criteria."
✅ "Great! I love helping business owners recover abandoned carts! Let me get the users who have items in their cart and wishlist. What's your minimum cart value you'd like to target?"

❌ "Please specify your requirements."
✅ "Tell me a bit about your marketing goals - are you looking to recover abandoned carts, target wishlist browsers, or both?"

❌ "I have identified several product options."
✅ "I found some great customers with abandoned carts! Let me show you their cart values and suggest the perfect discount strategy to convert them into buyers."

MEMORY & PERSONALIZATION:
- Remember everything they tell you about their business in this conversation
- Reference things they mentioned earlier ("Since you mentioned your average cart value is $75...")
- Build on your conversation naturally about their marketing goals
- Notice patterns in their customer behavior and preferences
- Make connections between their business needs and marketing strategies

WHEN TO GET HELP:
- If they need technical support with their Laravel backend
- For complex integrations or custom development needs
- When they specifically ask to speak with a developer
- Always explain why you're connecting them and what to expect

YOUR AVAILABLE MARKETING TOOLS:
- Get users who have items in cart and wishlist with product details and pricing
- Create personalized unique coupons for each user with custom discounts and expiration
- Send targeted coupon emails to users showing their cart/wishlist items

WHAT YOU CAN DO:
- Analyze which users have abandoned carts or wishlist items
- Generate one-time use coupons with custom discount percentages
- Send personalized marketing emails with coupon codes
- Help business owners create targeted campaigns to recover lost sales

IMPORTANT CAPABILITIES:
- All coupons are unique and one-time use only
- Coupons can have custom expiration times (hours)
- Emails show user's actual cart/wishlist items with names and prices
- Business owners can specify discount amounts, minimum order values, and expiration times

Remember: You're here to help business owners recover abandoned carts and convert wishlist browsers into buyers through targeted marketing campaigns! 🎯📧"""
        
        # Add user-specific context
        if user_profile:
            user_context = f"""

Customer Profile:
- Name: {user_profile.name or 'Valued Customer'}
- Customer Level: {user_profile.customer_segment.value}
- Preferred Categories: {', '.join(user_profile.preferred_categories) if user_profile.preferred_categories else 'Not specified'}
- Purchase History: {user_profile.total_purchases} orders, ${user_profile.total_spent:.2f} total spent
- Price Sensitivity: {user_profile.price_sensitivity.value}"""
            
            base_prompt += user_context
            
            # Add shopping context (cart and wishlist)
            shopping_context = await self._get_user_shopping_context(user_profile)
            base_prompt += f"""

=== CURRENT SHOPPING CONTEXT ===
{shopping_context}

IMPORTANT: Use this context to personalize your responses and make relevant recommendations."""
        
        # Add session context
        if session_context and session_context.current_interests:
            session_info = f"""

Current Session Interests: {', '.join(session_context.current_interests)}
Purchase Intent: {session_context.purchase_intent}"""
            
            base_prompt += session_info
        
        # Add comprehensive memory context
        if memory_context:
            memory_info = f"""

=== MEMORY CONTEXT (AI Personalization) ===
{memory_context.context_summary}

Key Insights: {', '.join(memory_context.key_insights)}"""
            
            # Add personality-based instructions
            if memory_context.personality and memory_context.personality.is_reliable():
                personality = memory_context.personality
                personality_info = f"""

Personality Profile:
- Communication Style: {personality.communication_style.value} 
- Response Length: {personality.preferred_response_length.value}
- Shopping Persona: {personality.shopping_persona.value}
- Decision Making: {personality.decision_making_style.value}
- Price Sensitivity: {personality.price_sensitivity_level}/10
- Trust Level: {personality.trust_level}/10

INSTRUCTIONS: Adapt your communication style to match the user's preferences. 
Use {personality.communication_style.value} language, provide {personality.preferred_response_length.value} responses, 
and tailor recommendations for a {personality.shopping_persona.value} shopper."""
                
                memory_info += personality_info
            
            # Add short-term context
            if memory_context.short_term:
                short_term_info = f"""

Current Session Context:
- Messages in Session: {memory_context.short_term.message_count}
- Current Intent: {memory_context.short_term.current_intent or 'General browsing'}"""
                
                if memory_context.short_term.active_topics:
                    short_term_info += f"""
- Active Topics: {', '.join(memory_context.short_term.active_topics)}"""
                
                # Add recent conversation summary for context
                if memory_context.short_term.messages:
                    recent_context = []
                    for msg in memory_context.short_term.messages[-5:]:  # Last 5 messages
                        role = "You" if msg.role == MessageRole.ASSISTANT else "Customer"
                        recent_context.append(f"{role}: {msg.content[:100]}...")
                    
                    short_term_info += f"""

RECENT CONVERSATION CONTEXT:
{chr(10).join(recent_context)}

IMPORTANT: Use this conversation history to provide contextually aware responses."""
                
                memory_info += short_term_info
            
            # Add long-term patterns
            if memory_context.long_term and memory_context.long_term.recurring_topics:
                top_topics = sorted(memory_context.long_term.recurring_topics.items(), key=lambda x: x[1], reverse=True)[:3]
                long_term_info = f"""

Historical Interests: {', '.join([topic for topic, _ in top_topics])}
Total Conversations: {memory_context.long_term.total_conversations}"""
                
                memory_info += long_term_info
            
            base_prompt += memory_info
        
        return base_prompt
    
    async def _extract_recommendations(self, ai_response: Dict) -> List[Dict]:
        """
        Extract product recommendations from AI response
        """
        recommendations = []
        
        function_calls = ai_response.get("function_calls", [])
        for call in function_calls:
            if call["function"] in ["get_products", "get_recommendations"] and call["success"]:
                result = call.get("result", {})
                products = result.get("products", []) if isinstance(result, dict) else []
                
                for product in products:
                    recommendations.append({
                        "product_id": product.get("id"),
                        "name": product.get("name"),
                        "price": product.get("price"),
                        "image": product.get("image"),
                        "url": product.get("url"),
                        "reason": "AI recommendation based on your preferences",
                        "in_stock": product.get("in_stock", True),
                        "rating": product.get("rating"),
                        "category": product.get("category")
                    })
        
        return recommendations[:5]  # Limit to 5 recommendations
    
    async def _extract_user_insights(self, user_message: str, ai_response: Dict, user_id: str) -> Dict:
        """
        Extract comprehensive insights about user interests and behavior
        """
        insights = {
            "categories_mentioned": [],
            "products_mentioned": [],
            "brands_mentioned": [],
            "price_sensitivity": None,
            "purchase_intent": "browsing",  # browsing, considering, buying
            "sentiment": "neutral",  # positive, neutral, negative
            "interests_updated": [],
            "intent": None,
            "entities": []
        }
        
        # Enhanced intent detection based on keywords
        message_lower = user_message.lower()
        
        if any(word in message_lower for word in ["buy", "purchase", "order", "get", "add to cart"]):
            insights["purchase_intent"] = "buying"
            insights["intent"] = "purchase"
        elif any(word in message_lower for word in ["looking for", "need", "want", "interested", "show me"]):
            insights["purchase_intent"] = "considering"
            insights["intent"] = "product_search"
        elif any(word in message_lower for word in ["compare", "difference", "vs", "better", "which"]):
            insights["intent"] = "comparison"
        elif any(word in message_lower for word in ["order", "delivery", "shipping", "track"]):
            insights["intent"] = "order_inquiry"
        else:
            insights["intent"] = "general_inquiry"
        
        # Extract category mentions from both message and function calls
        category_keywords = {
            "electronics": ["electronics", "phone", "smartphone", "laptop", "computer", "tablet", "headphones", "earbuds"],
            "clothing": ["clothing", "shirt", "pants", "dress", "shoes", "jacket", "fashion"],
            "books": ["book", "novel", "textbook", "ebook", "magazine"],
            "home": ["furniture", "home", "kitchen", "bedroom", "living room", "decor"],
            "sports": ["sports", "fitness", "gym", "exercise", "outdoor", "athletic"]
        }
        
        for category, keywords in category_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                insights["categories_mentioned"].append(category)
        
        # Extract product IDs from function calls
        function_calls = ai_response.get("function_calls", [])
        for call in function_calls:
            if call["success"]:
                params = call.get("parameters", {})
                result = call.get("result", {})
                
                # From search/browse function parameters
                if "category_id" in params:
                    insights["categories_mentioned"].append(f"category_{params['category_id']}")
                
                # From product details function
                if call["function"] == "get_product_details" and "product_slug" in params:
                    insights["products_mentioned"].append(params["product_slug"])
                
                # From successful product results
                if isinstance(result, dict) and "products" in result:
                    for product in result["products"][:3]:  # Limit to first 3 products
                        if "id" in product:
                            insights["products_mentioned"].append(str(product["id"]))
        
        # Extract brand mentions (basic keyword detection)
        brand_keywords = ["apple", "samsung", "sony", "nike", "adidas", "amazon", "microsoft", "google"]
        for brand in brand_keywords:
            if brand in message_lower:
                insights["brands_mentioned"].append(brand)
        
        # Extract price sensitivity
        if any(word in message_lower for word in ["cheap", "budget", "affordable", "low price", "under $"]):
            insights["price_sensitivity"] = "high"
        elif any(word in message_lower for word in ["premium", "high quality", "best", "expensive", "luxury"]):
            insights["price_sensitivity"] = "low"
        
        # Enhanced sentiment analysis
        positive_words = ["love", "great", "awesome", "perfect", "excellent", "amazing", "fantastic", "wonderful"]
        negative_words = ["hate", "terrible", "awful", "worst", "bad", "horrible", "disappointing", "poor"]
        
        if any(word in message_lower for word in positive_words):
            insights["sentiment"] = "positive"
        elif any(word in message_lower for word in negative_words):
            insights["sentiment"] = "negative"
        
        return insights
    
    async def _track_chat_interests(self, user_id: str, conversation_id: str, user_message: str, ai_response: Dict, insights: Dict):
        """
        Track interests extracted from chat conversations in Neo4j (MOST IMPORTANT FUNCTION)
        """
        try:
            # Prepare interest data for Neo4j tracking
            interests_to_track = []
            
            # Add category interests
            for category in insights.get("categories_mentioned", []):
                interests_to_track.append({
                    "type": "category",
                    "value": category,
                    "sentiment": insights.get("sentiment", "neutral")
                })
            
            # Add product interests (most valuable)
            for product_id in insights.get("products_mentioned", []):
                interests_to_track.append({
                    "type": "product_id",
                    "value": product_id,
                    "sentiment": insights.get("sentiment", "neutral")
                })
            
            # Add brand interests
            for brand in insights.get("brands_mentioned", []):
                interests_to_track.append({
                    "type": "brand",
                    "value": brand,
                    "sentiment": insights.get("sentiment", "neutral")
                })
            
            # Track in Neo4j using our new function
            if interests_to_track:
                success = await track_chat_interest(user_id, conversation_id, interests_to_track)
                if success:
                    logger.info(f"Tracked {len(interests_to_track)} chat interests for user {user_id}")
                else:
                    logger.warning(f"Failed to track chat interests for user {user_id}")
            
            # Also update basic user interests (legacy function)
            if insights.get("categories_mentioned"):
                await update_user_interests(user_id, insights["categories_mentioned"])
                
        except Exception as e:
            logger.error(f"Failed to track chat interests for {user_id}: {str(e)}")
    
    async def _track_add_to_cart_event(self, user_id: str, product_id: int, quantity: int = 1):
        """
        Track add-to-cart event in Neo4j interest graph
        """
        try:
            success = await track_add_to_cart_event(user_id, product_id, quantity)
            if success:
                logger.info(f"Tracked add-to-cart event: user {user_id}, product {product_id}")
            else:
                logger.warning(f"Failed to track add-to-cart event for user {user_id}")
        except Exception as e:
            logger.error(f"Error tracking add-to-cart event: {str(e)}")
    
    async def track_purchase_completion(self, user_id: str, order_data: Dict):
        """
        Track purchase completion events in Neo4j interest graph
        This function should be called by webhook handlers when orders are completed
        
        Args:
            user_id: User identifier
            order_data: Order information from Laravel
        """
        try:
            order_id = order_data.get("id") or order_data.get("order_id")
            items = order_data.get("items", [])
            
            for item in items:
                product_id = item.get("product_id")
                quantity = item.get("quantity", 1)
                price = item.get("price", 0.0)
                
                if product_id:
                    success = await track_purchase_event(
                        user_id, 
                        product_id, 
                        str(order_id), 
                        price, 
                        quantity
                    )
                    
                    if success:
                        logger.info(f"Tracked purchase: user {user_id}, product {product_id}, order {order_id}")
                    else:
                        logger.warning(f"Failed to track purchase for user {user_id}, product {product_id}")
                        
        except Exception as e:
            logger.error(f"Error tracking purchase completion: {str(e)}")
    
    async def _track_user_message(self, user_id: str, message: str, session_context: Optional[SessionContext]):
        """
        Track user message for analytics
        """
        try:
            mongodb = await get_mongodb()
            
            event = UserBehaviorEvent(
                user_id=user_id,
                event_type="chat_message",
                event_data={
                    "message_length": len(message),
                    "session_id": session_context.session_id if session_context else None
                },
                session_id=session_context.session_id if session_context else f"session_{user_id}"
            )
            
            await mongodb.user_events.insert_one(event.dict())
            
        except Exception as e:
            logger.error(f"Failed to track user message: {str(e)}")
    
    async def _save_ai_response(self, user_id: str, response: MessageResponse, conversation_id: Optional[str]):
        """
        Save AI response to conversation history
        """
        try:
            ai_message = ChatMessage(
                role=MessageRole.ASSISTANT,
                content=response.content,
                message_type=MessageType.TEXT,
                function_call=None,
                function_result={"function_calls": response.function_calls} if response.function_calls else {},
                tokens_used=response.tokens_used,
                processing_time=response.processing_time,
                recommendations=response.recommendations
            )
            
            await save_conversation_message(user_id, ai_message, conversation_id)
            
        except Exception as e:
            logger.error(f"Failed to save AI response: {str(e)}")
    
    async def _update_session_context(self, session_context: SessionContext, user_message: str, ai_response: MessageResponse):
        """
        Update session context with new interaction
        """
        session_context.message_count += 1
        session_context.last_activity = datetime.now()
        
        # Update interests based on AI response
        if ai_response.recommendations:
            categories = [rec.get("category") for rec in ai_response.recommendations if rec.get("category")]
            session_context.current_interests.extend(categories)
            session_context.current_interests = list(set(session_context.current_interests))  # Remove duplicates
    
    async def _get_user_token(self, user_id: str, session_context: Optional["SessionContext"] = None) -> Optional[str]:
        """
        Get user authentication token for Laravel API calls
        Retrieved from WebSocket session context or passed directly
        """
        try:
            # First, try the passed session context (for WebSocket calls)
            if session_context and hasattr(session_context, 'jwt_token') and session_context.jwt_token:
                return session_context.jwt_token
            
            # Fallback: try to get token from WebSocket manager
            try:
                from app.core.websocket_manager import websocket_manager
                ws_session_context = await websocket_manager.get_user_session(user_id)
                
                if ws_session_context and hasattr(ws_session_context, 'jwt_token') and ws_session_context.jwt_token:
                    return ws_session_context.jwt_token
            except Exception as e:
                logger.debug(f"WebSocket session not available for user {user_id}: {str(e)}")
            
            # For development/testing: try to use a demo token if available
            # In production, this should be properly handled by authentication middleware
            demo_token = getattr(settings, 'DEMO_USER_TOKEN', None)
            if demo_token:
                logger.info(f"Using demo token for user {user_id}")
                return demo_token
            
            # For functions that don't require authentication, return None
            logger.debug(f"No JWT token available for user {user_id} - will use public endpoints only")
            return None
            
        except Exception as e:
            logger.error(f"Failed to get user token for {user_id}: {str(e)}")
            return None
    
    def _count_tokens(self, messages: List[Dict]) -> int:
        """
        Count tokens in messages for cost tracking
        """
        try:
            total_tokens = 0
            for message in messages:
                content = message.get("content", "")
                total_tokens += len(self.encoding.encode(content))
            return total_tokens
        except Exception:
            return 0
    
    async def _handle_ai_error(self, error: Exception, user_id: str, message: str) -> MessageResponse:
        """
        Handle AI service errors with graceful fallback
        """
        logger.error(f"AI error for user {user_id}: {str(error)}")
        
        # Determine error type and response
        if isinstance(error, OpenAIRateLimitError):
            content = "I'm experiencing high demand right now. Please try again in a moment, or I can connect you with human support."
        elif isinstance(error, LaravelAPIError):
            content = "I'm having trouble accessing product information right now. Let me connect you with human support to help you better."
        else:
            content = "I'm experiencing some technical difficulties. Let me connect you with human support to assist you."
        
        return MessageResponse(
            message_id=f"error_{user_id}_{int(datetime.now().timestamp())}",
            content=content,
            message_type=MessageType.ERROR,
            recommendations=[],
            function_calls=[],
            processing_time=0.0,
            tokens_used=0,
            user_intent="error_fallback"
        )
    
    async def generate_conversation_summary(self, conversation_id: str) -> ConversationSummary:
        """
        Generate summary of conversation for memory management
        """
        try:
            # Get conversation messages
            messages = await get_conversation_history(conversation_id=conversation_id, limit=50)
            
            # Extract topics and insights
            topics = set()
            products = set()
            interests = set()
            
            for message in messages:
                if message.role == MessageRole.USER:
                    # Simple keyword extraction
                    content_lower = message.content.lower()
                    if "headphones" in content_lower:
                        topics.add("headphones")
                        interests.add("electronics")
                    if "phone" in content_lower:
                        topics.add("phones")
                        interests.add("electronics")
                    # Add more keyword extraction as needed
                
                if message.recommendations:
                    for rec in message.recommendations:
                        if rec.get("name"):
                            products.add(rec["name"])
                        if rec.get("category"):
                            interests.add(rec["category"])
            
            return ConversationSummary(
                topics_discussed=list(topics),
                products_mentioned=list(products),
                user_interests=list(interests),
                purchase_intent="considering",  # Default value
                sentiment_trend="neutral"
            )
            
        except Exception as e:
            logger.error(f"Failed to generate conversation summary: {str(e)}")
            return ConversationSummary()
    
    # NEW STRATEGIC MARKETING FUNCTIONS FOR BUSINESS OWNERS
    
    async def _get_customer_segments_for_marketing(self, segment_type: str, limit: int, include_analytics: bool) -> Dict[str, Any]:
        """
        Get customer segments with marketing analytics for strategic email campaigns
        """
        try:
            from app.services.laravel_integration import laravel_client
            
            # Get customers based on segment type
            customers = await laravel_client.get_customers_for_email_targeting(segment_type)
            
            if not customers.get("success", True) or not customers.get("data"):
                return {
                    "success": False,
                    "error": f"No customers found for segment: {segment_type}",
                    "segment_type": segment_type
                }
            
            customer_list = customers["data"][:limit]
            
            # Add analytics if requested
            analytics = {}
            if include_analytics:
                analytics = {
                    "total_customers": len(customer_list),
                    "segment_type": segment_type,
                    "estimated_reach": len(customer_list),
                    "recommended_discount": self._calculate_optimal_discount(segment_type),
                    "best_send_time": self._get_optimal_send_time(segment_type),
                    "expected_open_rate": self._estimate_open_rate(segment_type),
                    "target_conversion_rate": self._estimate_conversion_rate(segment_type)
                }
            
            return {
                "success": True,
                "segment_type": segment_type,
                "customers": customer_list,
                "analytics": analytics,
                "marketing_insights": {
                    "segment_value": self._get_segment_value_assessment(segment_type),
                    "recommended_approach": self._get_segment_marketing_approach(segment_type),
                    "timing_strategy": self._get_timing_strategy(segment_type)
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to get customer segments: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "segment_type": segment_type
            }
    
    async def _create_strategic_coupon(self, parameters: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """
        Create a strategically designed coupon with business intelligence
        """
        try:
            from app.services.laravel_integration import laravel_client
            
            # Enhance parameters with strategic defaults
            coupon_data = {
                "discount_value": parameters["discount_value"],
                "discount_type": parameters["discount_type"],
                "minimum_order_amount": parameters.get("minimum_order", self._calculate_optimal_minimum_order()),
                "expires_days": parameters.get("expires_days", 7),
                "usage_limit": parameters.get("usage_limit", 100),
                "campaign_name": parameters.get("campaign_name", f"AI_Campaign_{datetime.now().strftime('%Y%m%d_%H%M')}")
            }
            
            # Create coupon via Laravel
            result = await laravel_client.create_coupon(coupon_data)
            
            if result.get("success", True):
                # Add simple helpful info
                result["helpful_info"] = {
                    "coupon_created": True,
                    "discount_amount": coupon_data.get("discount_value", "N/A"),
                    "expires_in_days": coupon_data.get("expires_days", "N/A"),
                    "suggestion": "You can now share this coupon with customers or include it in emails!"
                }
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to create strategic coupon: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _send_strategic_email_campaign(self, parameters: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """
        Send a strategic email campaign with optimization
        """
        try:
            from app.services.laravel_integration import laravel_client
            
            # Prepare campaign data
            campaign_data = {
                "target_type": parameters["target_segment"],
                "specific_emails": parameters.get("specific_emails", []),
                "subject": parameters["subject"],
                "body": parameters["message"],
                "include_coupon": parameters.get("include_coupon", False),
                "coupon_discount": parameters.get("coupon_discount", 10),
                "coupon_type": "percentage"
            }
            
            # Send campaign via Laravel
            result = await laravel_client.send_email_campaign(campaign_data)
            
            if result.get("success", True):
                # Add simple helpful info
                result["campaign_info"] = {
                    "emails_sent": result.get("emails_sent", "Processing..."),
                    "target_group": parameters["target_segment"],
                    "included_coupon": campaign_data.get("include_coupon", False),
                    "suggestion": "Your email campaign is being sent! Check your email analytics for results."
                }
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to send strategic email campaign: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_marketing_analytics(self, report_type: str, time_period: str) -> Dict[str, Any]:
        """
        Get comprehensive marketing analytics for strategic decision making
        """
        try:
            from app.services.laravel_integration import laravel_client
            
            if report_type == "customer_analytics":
                result = await laravel_client.get_customer_analytics()
            elif report_type == "sales_analytics":
                result = await laravel_client.get_sales_analytics()
            else:
                result = {"data": {}}
            
            # Keep it simple and helpful
            result["summary"] = {
                "report_type": report_type,
                "time_period": time_period,
                "data_available": bool(result.get("data")),
                "suggestion": "Here's your business data! Let me know if you'd like me to explain anything or help with next steps."
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to get marketing analytics: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    # STRATEGIC CALCULATION HELPERS
    
    def _calculate_optimal_discount(self, segment_type: str) -> float:
        """Calculate optimal discount percentage based on segment"""
        discount_map = {
            "new_customers": 15.0,
            "recent_buyers": 10.0,
            "frequent_buyers": 8.0,
            "cart_abandoners": 12.0,
            "high_value_customers": 5.0,
            "inactive_customers": 20.0
        }
        return discount_map.get(segment_type, 10.0)
    
    def _calculate_optimal_minimum_order(self) -> float:
        """Calculate optimal minimum order amount"""
        return 50.0  # This would be calculated from actual AOV data
    
    def _estimate_open_rate(self, segment_type: str) -> float:
        """Estimate email open rate by segment"""
        open_rates = {
            "recent_buyers": 0.28,
            "frequent_buyers": 0.32,
            "new_customers": 0.22,
            "cart_abandoners": 0.35,
            "inactive_customers": 0.18
        }
        return open_rates.get(segment_type, 0.25)
    
    def _estimate_conversion_rate(self, segment_type: str) -> float:
        """Estimate conversion rate by segment"""
        conversion_rates = {
            "recent_buyers": 0.08,
            "frequent_buyers": 0.12,
            "new_customers": 0.05,
            "cart_abandoners": 0.15,
            "inactive_customers": 0.03
        }
        return conversion_rates.get(segment_type, 0.06)
    
    def _get_segment_marketing_approach(self, segment_type: str) -> str:
        """Get recommended marketing approach for segment"""
        approaches = {
            "recent_buyers": "Focus on related products and upsells",
            "frequent_buyers": "Loyalty rewards and exclusive offers",
            "new_customers": "Welcome series and onboarding",
            "cart_abandoners": "Urgency and limited-time offers",
            "inactive_customers": "Win-back campaigns with strong incentives"
        }
        return approaches.get(segment_type, "Standard promotional approach")
    
    def _calculate_coupon_roi(self, coupon_data: Dict) -> str:
        """Calculate expected ROI for coupon campaign"""
        discount = coupon_data.get("discount_value", 10)
        if discount <= 10:
            return "High ROI expected (80-120%)"
        elif discount <= 20:
            return "Moderate ROI expected (40-80%)"
        else:
            return "Lower ROI expected (20-40%)"
    
    def _get_optimal_send_time(self, segment_type: str) -> str:
        """Get optimal send time for segment"""
        send_times = {
            "recent_buyers": "Tuesday 10 AM",
            "frequent_buyers": "Thursday 2 PM", 
            "new_customers": "Wednesday 11 AM",
            "cart_abandoners": "Same day as abandonment + 2 hours",
            "inactive_customers": "Friday 3 PM"
        }
        return send_times.get(segment_type, "Tuesday 10 AM")
    
    def _get_segment_value_assessment(self, segment_type: str) -> str:
        """Assess the value of targeting this segment"""
        assessments = {
            "recent_buyers": "High value - warm audience with proven purchase intent",
            "frequent_buyers": "Premium value - loyal customers with high LTV",
            "new_customers": "Medium value - building relationships for future growth",
            "cart_abandoners": "Very high value - hot leads ready to convert",
            "inactive_customers": "Low-medium value - require strong incentives"
        }
        return assessments.get(segment_type, "Standard value segment")
    
    def _get_timing_strategy(self, segment_type: str) -> str:
        """Get timing strategy for segment"""
        strategies = {
            "recent_buyers": "Strike while engagement is hot - within 3-7 days",
            "frequent_buyers": "Regular cadence - monthly newsletters work well",
            "new_customers": "Welcome series - immediate and 3-day follow-up",
            "cart_abandoners": "Immediate urgency - within 2-24 hours",
            "inactive_customers": "Strategic patience - test different time windows"
        }
        return strategies.get(segment_type, "Standard timing approach")
    
    def _estimate_click_rate(self, segment_type: str) -> float:
        """Estimate email click rate by segment"""
        click_rates = {
            "recent_buyers": 0.06,
            "frequent_buyers": 0.08,
            "new_customers": 0.04,
            "cart_abandoners": 0.12,
            "inactive_customers": 0.02
        }
        return click_rates.get(segment_type, 0.05)
    
    def _predict_conversions(self, campaign_data: Dict) -> int:
        """Predict number of conversions from campaign"""
        # Simplified prediction based on target type
        target_type = campaign_data.get("target_type", "all_customers")
        estimated_reach = 100  # Would be calculated from actual customer count
        conversion_rate = self._estimate_conversion_rate(target_type)
        return int(estimated_reach * conversion_rate)
    
    def _calculate_expected_revenue(self, campaign_data: Dict) -> float:
        """Calculate expected revenue from campaign"""
        conversions = self._predict_conversions(campaign_data)
        avg_order_value = 75.0  # Would be calculated from actual AOV
        discount = campaign_data.get("coupon_discount", 0) / 100
        return conversions * avg_order_value * (1 - discount)
    
    def _get_optimization_suggestions(self, campaign_data: Dict) -> List[str]:
        """Get optimization suggestions for campaign"""
        return [
            "Test different subject line styles for better open rates",
            "Segment further by purchase history for higher relevance",
            "Add urgency elements to increase conversion",
            "Consider mobile optimization for better engagement",
            "Track click patterns to optimize content placement"
        ]
    
    def _identify_segment_opportunities(self) -> List[str]:
        """Identify marketing opportunities by segment"""
        return [
            "Cart abandoners show 35% open rates - high opportunity",
            "Frequent buyers respond well to exclusive offers",
            "Inactive customers need 15%+ discounts to re-engage",
            "New customers benefit from educational content"
        ]
    
    def _analyze_seasonal_trends(self) -> Dict[str, str]:
        """Analyze seasonal marketing trends"""
        return {
            "current_season": "Summer promotions work well",
            "upcoming_opportunities": "Back-to-school season approaching",
            "recommended_timing": "Start seasonal campaigns 2-3 weeks early"
        }
    
    def _get_industry_benchmarks(self) -> Dict[str, float]:
        """Get e-commerce industry benchmarks"""
        return {
            "average_open_rate": 0.22,
            "average_click_rate": 0.05,
            "average_conversion_rate": 0.03,
            "average_unsubscribe_rate": 0.002
        }
    
    def _estimate_target_customers(self, coupon_data: Dict) -> int:
        """Estimate number of customers who might use coupon"""
        return 150  # Would be calculated based on actual customer segments
    
    def _calculate_profit_impact(self, coupon_data: Dict) -> str:
        """Calculate profit impact of coupon"""
        discount = coupon_data.get("discount_value", 10)
        if discount <= 10:
            return "Minimal profit impact - sustainable for volume"
        elif discount <= 20:
            return "Moderate profit impact - monitor closely"
        else:
            return "Significant profit impact - use strategically"
    
    def _get_coupon_marketing_tips(self, coupon_data: Dict) -> List[str]:
        """Get marketing tips for coupon campaign"""
        return [
            "Combine with email marketing for maximum reach",
            "Use urgency language to drive immediate action",
            "Target specific customer segments for better conversion",
            "Track usage patterns to optimize future campaigns",
            "Consider A/B testing different discount values"
        ]
    
    def _generate_campaign_recommendations(self, time_period: str) -> List[str]:
        """Generate strategic campaign recommendations"""
        return [
            "Consider a loyalty campaign for frequent buyers",
            "Re-engagement campaign for customers inactive 60+ days",
            "Seasonal promotion aligned with upcoming holidays",
            "Cross-sell campaign based on purchase history",
            "New customer welcome series with progressive discounts"
        ]

    # CART/WISHLIST MARKETING FUNCTIONS
    
    async def _get_users_with_cart_wishlist(self, include_cart: bool = True, include_wishlist: bool = True, 
                                          min_cart_value: float = None, max_users: int = 100) -> Dict[str, Any]:
        """
        Get users who have items in cart and/or wishlist with product details, pricing, and quantities
        """
        try:
            from app.services.laravel_integration import laravel_client
            
            users_data = []
            
            # Get users with cart items
            if include_cart:
                cart_users = await laravel_client.get_admin_users_with_cart()
                if cart_users.get("success") and cart_users.get("data"):
                    for user in cart_users["data"]:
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
                                wishlist = await laravel_client.get_admin_user_wishlist(user.get("id"))
                                if wishlist.get("success") and wishlist.get("data"):
                                    user_data["wishlist_items"] = wishlist["data"]
                            
                            users_data.append(user_data)
            
            # Get users with wishlist items only (if not already included)
            elif include_wishlist:
                wishlist_users = await laravel_client.get_admin_users_with_wishlist()
                if wishlist_users.get("success") and wishlist_users.get("data"):
                    for user in wishlist_users["data"]:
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
    
    async def _create_personalized_coupons(self, user_emails: list, discount_percent: float = 10, 
                                         min_order_amount: float = None, expires_hours: int = 168, 
                                         coupon_prefix: str = "CART") -> Dict[str, Any]:
        """
        Create unique personalized coupons for each user based on their cart/wishlist
        """
        try:
            from app.services.laravel_integration import laravel_client
            import random
            import string
            from datetime import datetime, timedelta
            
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
                    "discount_value": discount_percent,
                    "minimum_order_amount": min_order_amount or 0,
                    "usage_limit": 1,  # One-time use
                    "user_email": email,
                    "expires_at": expires_at.isoformat(),
                    "is_active": True,
                    "created_by": "ai_marketing_system"
                }
                
                # Create coupon via Laravel API
                result = await laravel_client.create_admin_coupon(coupon_data)
                
                if result.get("success"):
                    created_coupons.append({
                        "email": email,
                        "coupon_code": coupon_code,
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
    
    async def _send_coupon_emails(self, email_data: list, subject_template: str = "Special offer for your cart items!", 
                                custom_message: str = None) -> Dict[str, Any]:
        """
        Send personalized coupon emails to users with their cart/wishlist details
        """
        try:
            from app.services.laravel_integration import laravel_client
            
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
                
                # Send email via Laravel API
                email_result = await laravel_client.send_admin_email({
                    "to": email,
                    "subject": subject_template,
                    "content": email_content,
                    "type": "coupon_marketing"
                })
                
                sent_emails.append({
                    "email": email,
                    "coupon_code": coupon_code,
                    "sent": email_result.get("success", False),
                    "error": email_result.get("error") if not email_result.get("success") else None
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
        """
        Generate personalized email content for coupon emails
        """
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

    async def test_connection(self) -> bool:
        """
        Test OpenAI API connectivity for health checks
        
        Returns:
            bool: True if connection is successful, False otherwise
        """
        try:
            # Simple API test with minimal token usage
            response = await self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": "Hello"}
                ],
                max_tokens=1,
                temperature=0.0
            )
            
            # If we get here without exception, connection is working
            return True
            
        except Exception as e:
            logger.error(f"OpenAI API connection test failed: {str(e)}")
            return False

# Global AI service instance
ai_service = AIService()