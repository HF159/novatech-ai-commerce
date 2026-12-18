"""
Laravel API Function Calling Integration

Implements OpenAI function calling for seamless Laravel API integration
with intelligent endpoint selection and parameter handling.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from openai import AsyncOpenAI

from app.config.settings import get_settings
from app.services.laravel_api_service import LaravelAPIService
from app.services.confusion_tracking_service import ConfusionTrackingService
from app.services.advanced_memory_service import AdvancedBusinessMemoryManager

logger = logging.getLogger(__name__)
settings = get_settings()


class LaravelFunctionCalling:
    """OpenAI function calling integration for Laravel APIs"""
    
    def __init__(self):
        self.ai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.laravel_service = LaravelAPIService()
        self.confusion_service = ConfusionTrackingService()
        self.memory_manager = AdvancedBusinessMemoryManager()
        
        # Initialize function definitions
        self.function_definitions = self._create_function_definitions()
        
    def _create_function_definitions(self) -> List[Dict[str, Any]]:
        """Create OpenAI function definitions for Laravel API endpoints"""
        return [
            {
                "name": "get_sales_analytics",
                "description": "Get sales performance analytics including revenue, trends, and growth metrics",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "date_from": {
                            "type": "string",
                            "format": "date",
                            "description": "Start date for analysis (YYYY-MM-DD)"
                        },
                        "date_to": {
                            "type": "string",
                            "format": "date",
                            "description": "End date for analysis (YYYY-MM-DD)"
                        },
                        "status": {
                            "type": "string",
                            "enum": ["pending", "processing", "shipped", "delivered", "cancelled"],
                            "description": "Filter by order status"
                        },
                        "customer_id": {
                            "type": "integer",
                            "description": "Filter by specific customer ID"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "get_product_analytics",
                "description": "Get product performance analytics including inventory, sales velocity, and stock levels",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "category_id": {
                            "type": "integer",
                            "description": "Filter by product category ID"
                        },
                        "search": {
                            "type": "string",
                            "description": "Search for specific products"
                        },
                        "featured": {
                            "type": "boolean",
                            "description": "Filter by featured products only"
                        },
                        "in_stock": {
                            "type": "boolean",
                            "description": "Filter by in-stock products only"
                        },
                        "sort_by": {
                            "type": "string",
                            "enum": ["name", "price", "created_at", "sales_count"],
                            "description": "Sort products by field"
                        },
                        "sort_direction": {
                            "type": "string",
                            "enum": ["asc", "desc"],
                            "description": "Sort direction"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "get_customer_analytics",
                "description": "Get customer behavior analytics including segmentation, retention, and value metrics",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "role": {
                            "type": "string",
                            "enum": ["user", "admin"],
                            "description": "Filter by user role"
                        },
                        "status": {
                            "type": "string",
                            "description": "Filter by customer status"
                        },
                        "search": {
                            "type": "string",
                            "description": "Search for specific customers"
                        },
                        "date_from": {
                            "type": "string",
                            "format": "date",
                            "description": "Start date for analysis"
                        },
                        "date_to": {
                            "type": "string",
                            "format": "date",
                            "description": "End date for analysis"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "get_order_analytics",
                "description": "Get order analytics including patterns, fulfillment efficiency, and customer satisfaction",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "status": {
                            "type": "string",
                            "enum": ["pending", "processing", "shipped", "delivered", "cancelled"],
                            "description": "Filter by order status"
                        },
                        "date_from": {
                            "type": "string",
                            "format": "date",
                            "description": "Start date for analysis"
                        },
                        "date_to": {
                            "type": "string",
                            "format": "date",
                            "description": "End date for analysis"
                        },
                        "customer_id": {
                            "type": "integer",
                            "description": "Filter by specific customer"
                        },
                        "search": {
                            "type": "string",
                            "description": "Search orders by order number or customer"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "get_category_analytics",
                "description": "Get category performance analytics for strategic merchandising decisions",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "include_products_count": {
                            "type": "boolean",
                            "description": "Include product count per category"
                        },
                        "hierarchy": {
                            "type": "boolean",
                            "description": "Include category hierarchy"
                        },
                        "search": {
                            "type": "string",
                            "description": "Search for specific categories"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "get_dashboard_overview",
                "description": "Get comprehensive dashboard overview with key business metrics",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "get_inventory_status",
                "description": "Get inventory status including stock levels, out-of-stock items, and low stock alerts",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "search_products",
                "description": "Search for specific products with advanced filtering",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "q": {
                            "type": "string",
                            "description": "Search query for products"
                        },
                        "category_id": {
                            "type": "integer",
                            "description": "Filter by category"
                        },
                        "min_price": {
                            "type": "number",
                            "description": "Minimum price filter"
                        },
                        "max_price": {
                            "type": "number",
                            "description": "Maximum price filter"
                        },
                        "featured": {
                            "type": "boolean",
                            "description": "Filter featured products"
                        },
                        "in_stock": {
                            "type": "boolean",
                            "description": "Filter in-stock products"
                        }
                    },
                    "required": ["q"]
                }
            },
            {
                "name": "get_product_details",
                "description": "Get detailed information about a specific product",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "product_id": {
                            "type": "integer",
                            "description": "Product ID to get details for"
                        }
                    },
                    "required": ["product_id"]
                }
            },
            {
                "name": "get_customer_details",
                "description": "Get detailed information about a specific customer",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "customer_id": {
                            "type": "integer",
                            "description": "Customer ID to get details for"
                        }
                    },
                    "required": ["customer_id"]
                }
            },
            {
                "name": "get_order_details",
                "description": "Get detailed information about a specific order",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "order_number": {
                            "type": "string",
                            "description": "Order number to get details for"
                        }
                    },
                    "required": ["order_number"]
                }
            },
            {
                "name": "send_email_campaign",
                "description": "Send an email campaign to customers with customizable content and targeting",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "subject": {
                            "type": "string",
                            "description": "Email subject line"
                        },
                        "content": {
                            "type": "string",
                            "description": "Email content/message"
                        },
                        "target_audience": {
                            "type": "string",
                            "enum": ["all_customers", "recent_customers", "loyal_customers", "inactive_customers", "custom_segment"],
                            "description": "Target audience for the email"
                        },
                        "customer_segment": {
                            "type": "string",
                            "description": "Custom customer segment criteria (if target_audience is custom_segment)"
                        },
                        "include_coupon": {
                            "type": "boolean",
                            "description": "Whether to include a promotional coupon"
                        },
                        "coupon_discount": {
                            "type": "number",
                            "description": "Discount percentage for coupon (if include_coupon is true)"
                        },
                        "email_template": {
                            "type": "string",
                            "enum": ["promotional", "newsletter", "announcement", "reminder", "custom"],
                            "description": "Email template to use"
                        }
                    },
                    "required": ["subject", "content", "target_audience"]
                }
            },
            {
                "name": "send_customer_email",
                "description": "Send a personalized email to a specific customer",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "customer_id": {
                            "type": "integer",
                            "description": "Customer ID to send email to"
                        },
                        "email_address": {
                            "type": "string",
                            "description": "Customer's email address (alternative to customer_id)"
                        },
                        "subject": {
                            "type": "string",
                            "description": "Email subject line"
                        },
                        "message": {
                            "type": "string",
                            "description": "Email message content"
                        },
                        "email_type": {
                            "type": "string",
                            "enum": ["support", "promotional", "order_update", "welcome", "follow_up", "custom"],
                            "description": "Type of email being sent"
                        },
                        "include_order_details": {
                            "type": "boolean",
                            "description": "Whether to include customer's recent order details"
                        }
                    },
                    "required": ["subject", "message"]
                }
            },
            {
                "name": "create_coupon",
                "description": "Create a new promotional coupon code",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "code": {
                            "type": "string",
                            "description": "Coupon code (leave empty for auto-generation)"
                        },
                        "discount_type": {
                            "type": "string",
                            "enum": ["percentage", "fixed_amount"],
                            "description": "Type of discount"
                        },
                        "discount_value": {
                            "type": "number",
                            "description": "Discount amount (percentage or fixed amount)"
                        },
                        "minimum_order_amount": {
                            "type": "number",
                            "description": "Minimum order amount for coupon to apply"
                        },
                        "expiry_date": {
                            "type": "string",
                            "format": "date",
                            "description": "Coupon expiry date (YYYY-MM-DD)"
                        },
                        "usage_limit": {
                            "type": "integer",
                            "description": "Maximum number of times coupon can be used"
                        },
                        "description": {
                            "type": "string",
                            "description": "Description of the coupon"
                        }
                    },
                    "required": ["discount_type", "discount_value"]
                }
            }
        ]
    
    async def process_business_query_with_functions(
        self, 
        user_id: str, 
        query: str
    ) -> Dict[str, Any]:
        """
        Process business query using OpenAI function calling
        
        Args:
            user_id: Business owner ID
            query: Business query
            
        Returns:
            Processed response with function call results
        """
        try:
            # Get user context for personalized function calling
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            # Build system prompt with context
            system_prompt = self._build_function_calling_system_prompt(context)
            
            # Check for potential confusion before making calls
            confusion_check = await self.confusion_service.check_potential_confusion(
                user_id, query, "function_calling"
            )
            
            # Make function calling request
            response = await self.ai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                functions=self.function_definitions,
                function_call="auto",
                max_tokens=2000,
                temperature=0.4
            )
            
            message = response.choices[0].message
            
            # Process function calls if present
            if message.function_call:
                function_result = await self._execute_function_call(
                    user_id, 
                    message.function_call, 
                    query
                )
                
                # Generate final response with function results
                final_response = await self._generate_final_response(
                    user_id, 
                    query, 
                    function_result, 
                    context
                )
                
                return {
                    "response": final_response["response"],
                    "function_used": message.function_call.name,
                    "function_parameters": json.loads(message.function_call.arguments),
                    "data_accessed": function_result.get("data_accessed", []),
                    "endpoints_used": function_result.get("endpoints_used", []),
                    "insights": final_response.get("insights", []),
                    "recommendations": final_response.get("recommendations", []),
                    "alerts": final_response.get("alerts", []),
                    "confusion_check": confusion_check,
                    "processing_time": function_result.get("processing_time", 0)
                }
            else:
                # No function call needed, return direct response
                return {
                    "response": message.content,
                    "function_used": None,
                    "function_parameters": {},
                    "data_accessed": [],
                    "endpoints_used": [],
                    "insights": [],
                    "recommendations": [],
                    "alerts": [],
                    "confusion_check": confusion_check,
                    "processing_time": 0
                }
                
        except Exception as e:
            logger.error(f"Failed to process business query with functions: {str(e)}")
            return {
                "response": f"I apologize, but I encountered an error processing your business query: {str(e)}",
                "error": str(e),
                "function_used": None,
                "function_parameters": {},
                "data_accessed": [],
                "endpoints_used": [],
                "processing_time": 0
            }
    
    def _build_function_calling_system_prompt(self, context: Any) -> str:
        """Build system prompt for function calling with user context"""
        return f"""
You are a business AI assistant with access to comprehensive Laravel API functions for business analytics.

USER CONTEXT:
Business Settings: {json.dumps(context.business_settings.dict(), indent=2)}
Owner Personality: {json.dumps(context.owner_personality.dict(), indent=2)}
Notes (API Preferences): {json.dumps(context.notes.dict(), indent=2)}

FUNCTION CALLING GUIDELINES:
1. Use appropriate functions based on the query type
2. Consider user's business priorities when selecting functions
3. Apply filters that match the user's typical preferences
4. Avoid patterns that previously caused confusion (check notes)
5. Match the user's preferred data format and communication style

AVAILABLE FUNCTIONS:
- get_sales_analytics: For revenue, sales trends, growth metrics
- get_product_analytics: For inventory, product performance, stock levels
- get_customer_analytics: For customer behavior, segmentation, retention
- get_order_analytics: For order patterns, fulfillment efficiency
- get_category_analytics: For category performance, merchandising
- get_dashboard_overview: For comprehensive business overview
- get_inventory_status: For stock levels and inventory alerts
- search_products: For finding specific products
- get_product_details: For detailed product information
- get_customer_details: For detailed customer information
- get_order_details: For detailed order information
- send_email_campaign: For sending marketing emails to customer segments
- send_customer_email: For sending personalized emails to specific customers
- create_coupon: For creating promotional discount codes

PERSONALIZATION:
- Communication style: {context.owner_personality.communication_style}
- Preferred response length: {context.owner_personality.response_preferences.length}
- Business priorities: {context.business_settings.business_priorities}
- Key metrics focus: {context.business_settings.key_metrics_focus}

Choose the most appropriate function(s) and parameters based on the query and user context.
"""
    
    async def _execute_function_call(
        self, 
        user_id: str, 
        function_call: Any, 
        original_query: str
    ) -> Dict[str, Any]:
        """Execute the function call and return results"""
        try:
            function_name = function_call.name
            function_args = json.loads(function_call.arguments)
            
            start_time = datetime.now()
            
            # Map function names to endpoint keys
            function_to_endpoint = {
                "get_sales_analytics": "sales_analytics",
                "get_product_analytics": "product_analytics",
                "get_customer_analytics": "customer_analytics",
                "get_order_analytics": "order_analytics",
                "get_category_analytics": "category_analytics",
                "get_dashboard_overview": "dashboard_stats",
                "get_inventory_status": "inventory_status",
                "search_products": "product_search",
                "get_product_details": "product_details",
                "get_customer_details": "customer_details",
                "get_order_details": "order_details",
                "send_email_campaign": "send_email_campaign",
                "send_customer_email": "send_customer_email",
                "create_coupon": "create_coupon"
            }
            
            endpoint_key = function_to_endpoint.get(function_name)
            if not endpoint_key:
                raise ValueError(f"Unknown function: {function_name}")
            
            # Handle special cases for detail functions
            if function_name == "get_product_details":
                endpoint_key = "product_details"
                product_id = function_args.get("product_id")
                # Update endpoint with product ID
                self.laravel_service.endpoint_mapping[endpoint_key].endpoint = f"/api/admin/products/{product_id}"
            
            elif function_name == "get_customer_details":
                endpoint_key = "customer_details"
                customer_id = function_args.get("customer_id")
                self.laravel_service.endpoint_mapping[endpoint_key].endpoint = f"/api/admin/users/{customer_id}"
            
            elif function_name == "get_order_details":
                endpoint_key = "order_details"
                order_number = function_args.get("order_number")
                self.laravel_service.endpoint_mapping[endpoint_key].endpoint = f"/api/admin/orders/{order_number}"
            
            # Handle email and coupon functions
            elif function_name == "send_email_campaign":
                # Build campaign data for Laravel service
                campaign_data = {
                    "subject": function_args.get("subject"),
                    "body": function_args.get("content"),
                    "target_type": "specific_emails",
                    "specific_emails": ["admin@example.com"],  # This would be replaced with actual customer emails
                    "include_coupon": function_args.get("include_coupon", False),
                    "coupon_code": None  # Would be generated if include_coupon is True
                }
                result = await self.laravel_service.send_email_campaign(campaign_data)
                processing_time = (datetime.now() - start_time).total_seconds()
                return {
                    "result": result,
                    "endpoint_used": "send_email_campaign",
                    "function_name": function_name,
                    "function_parameters": function_args,
                    "data_accessed": ["email_campaign"],
                    "endpoints_used": ["send_email_campaign"],
                    "processing_time": processing_time
                }
            
            elif function_name == "send_customer_email":
                # Extract customer ID or email address
                customer_id = function_args.get("customer_id")
                email_address = function_args.get("email_address")
                
                # Use customer_id if provided, otherwise use email_address as fallback
                if customer_id:
                    result = await self.laravel_service.send_customer_email(
                        customer_id=str(customer_id),
                        subject=function_args.get("subject"),
                        content=function_args.get("message")
                    )
                else:
                    # For email address, use email campaign method with single recipient
                    campaign_data = {
                        "subject": function_args.get("subject"),
                        "body": function_args.get("message"),
                        "target_type": "specific_emails",
                        "specific_emails": [email_address] if email_address else []
                    }
                    result = await self.laravel_service.send_email_campaign(campaign_data)
                processing_time = (datetime.now() - start_time).total_seconds()
                return {
                    "result": result,
                    "endpoint_used": "send_customer_email",
                    "function_name": function_name,
                    "function_parameters": function_args,
                    "data_accessed": ["customer_email"],
                    "endpoints_used": ["send_customer_email"],
                    "processing_time": processing_time
                }
            
            elif function_name == "create_coupon":
                # Build coupon data for Laravel service
                coupon_data = {
                    "code": function_args.get("code"),
                    "discount_type": function_args.get("discount_type"),
                    "discount_value": function_args.get("discount_value"),
                    "minimum_order_amount": function_args.get("minimum_order_amount"),
                    "expiry_date": function_args.get("expiry_date"),
                    "usage_limit": function_args.get("usage_limit"),
                    "description": function_args.get("description")
                }
                result = await self.laravel_service.create_coupon(coupon_data)
                processing_time = (datetime.now() - start_time).total_seconds()
                return {
                    "result": result,
                    "endpoint_used": "create_coupon",
                    "function_name": function_name,
                    "function_parameters": function_args,
                    "data_accessed": ["coupon_creation"],
                    "endpoints_used": ["create_coupon"],
                    "processing_time": processing_time
                }
            
            # Call Laravel API for other functions
            result = await self.laravel_service.call_endpoint_with_smart_filtering(
                endpoint_key=endpoint_key,
                ai_query=original_query,
                user_id=user_id,
                explicit_filters=function_args
            )
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return {
                "result": result,
                "endpoint_used": endpoint_key,
                "function_name": function_name,
                "function_parameters": function_args,
                "data_accessed": result.get("data_summary", {}).keys(),
                "endpoints_used": [endpoint_key],
                "processing_time": processing_time
            }
            
        except Exception as e:
            logger.error(f"Failed to execute function call: {str(e)}")
            return {
                "result": {"error": str(e)},
                "endpoint_used": None,
                "function_name": function_call.name,
                "function_parameters": {},
                "data_accessed": [],
                "endpoints_used": [],
                "processing_time": 0
            }
    
    async def _generate_final_response(
        self, 
        user_id: str, 
        original_query: str, 
        function_result: Dict[str, Any], 
        context: Any
    ) -> Dict[str, Any]:
        """Generate final response using function call results"""
        try:
            # Build response generation prompt
            response_prompt = f"""
            Generate a comprehensive business response based on the function call results.
            
            Original Query: "{original_query}"
            Function Used: {function_result.get("function_name", "unknown")}
            Function Parameters: {json.dumps(function_result.get("function_parameters", {}), indent=2)}
            
            Function Result: {json.dumps(function_result.get("result", {}), indent=2, default=str)}
            
            User Context:
            - Communication style: {context.owner_personality.communication_style}
            - Response preferences: {context.owner_personality.response_preferences.dict()}
            - Business priorities: {context.business_settings.business_priorities}
            - Key metrics focus: {context.business_settings.key_metrics_focus}
            
            Generate a response that:
            1. Directly answers the original query
            2. Matches the user's communication style and preferences
            3. Highlights information relevant to their business priorities
            4. Provides actionable insights and recommendations
            5. Includes any important alerts or findings
            
            Return JSON:
            {{
                "response": "Main response text in user's preferred style",
                "insights": ["key insight 1", "key insight 2"],
                "recommendations": ["actionable recommendation 1", "actionable recommendation 2"],
                "alerts": ["important alert 1", "important alert 2"],
                "summary": "Brief summary of key findings"
            }}
            """
            
            response = await self.ai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": response_prompt}],
                max_tokens=1200,
                temperature=0.4
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Failed to generate final response: {str(e)}")
            return {
                "response": f"I retrieved your business data successfully. {function_result.get('result', {}).get('response', 'Data processed.')}",
                "insights": [],
                "recommendations": [],
                "alerts": [],
                "summary": "Business data retrieved and processed"
            }
    
    async def get_available_functions(self, user_id: str) -> List[Dict[str, Any]]:
        """Get list of available functions with user-specific recommendations"""
        try:
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            # Add usage statistics and recommendations
            function_info = []
            for func_def in self.function_definitions:
                # Check if function aligns with user's business priorities
                relevance_score = await self._calculate_function_relevance(
                    func_def, context
                )
                
                function_info.append({
                    "name": func_def["name"],
                    "description": func_def["description"],
                    "parameters": func_def["parameters"],
                    "relevance_score": relevance_score,
                    "recommended": relevance_score > 0.7
                })
            
            # Sort by relevance
            function_info.sort(key=lambda x: x["relevance_score"], reverse=True)
            
            return function_info
            
        except Exception as e:
            logger.error(f"Failed to get available functions: {str(e)}")
            return self.function_definitions
    
    async def _calculate_function_relevance(
        self, 
        function_def: Dict[str, Any], 
        context: Any
    ) -> float:
        """Calculate relevance score for a function based on user context"""
        try:
            score = 0.5  # Base score
            
            function_name = function_def["name"]
            description = function_def["description"].lower()
            
            # Check alignment with business priorities
            for priority in context.business_settings.business_priorities:
                if priority.lower() in description:
                    score += 0.2
            
            # Check alignment with key metrics focus
            for metric in context.business_settings.key_metrics_focus:
                if metric.lower() in description:
                    score += 0.1
            
            # Check usage frequency
            endpoint_key = function_name.replace("get_", "").replace("_", "_")
            usage_count = context.business_settings.frequently_accessed_endpoints.get(endpoint_key, 0)
            score += min(usage_count * 0.05, 0.3)
            
            return min(score, 1.0)
            
        except Exception as e:
            logger.error(f"Failed to calculate function relevance: {str(e)}")
            return 0.5