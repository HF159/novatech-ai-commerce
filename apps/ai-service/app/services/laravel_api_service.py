"""
Laravel API Integration Service

Implements smart endpoint mapping, filtering, and function calling integration
for unlimited Laravel API access with confusion tracking and learning.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import httpx
from openai import AsyncOpenAI

from app.config.settings import get_settings
from app.services.advanced_memory_service import AdvancedBusinessMemoryManager

logger = logging.getLogger(__name__)
settings = get_settings()


class QueryType(str, Enum):
    """Business query types"""
    SALES_ANALYTICS = "sales_analytics"
    PRODUCT_ANALYTICS = "product_analytics"
    CUSTOMER_ANALYTICS = "customer_analytics"
    ORDER_ANALYTICS = "order_analytics"
    CATEGORY_ANALYTICS = "category_analytics"
    INVENTORY_MANAGEMENT = "inventory_management"
    GENERAL_BUSINESS = "general_business"


@dataclass
class EndpointConfig:
    """Configuration for Laravel API endpoints"""
    endpoint: str
    method: str
    prompt: str
    filters: List[str]
    search_capability: bool
    search_params: List[str]
    requires_auth: bool = True
    query_type: QueryType = QueryType.GENERAL_BUSINESS


class LaravelAPIService:
    """Service for Laravel API integration with intelligent mapping and filtering"""
    
    def __init__(self):
        self.memory_manager = AdvancedBusinessMemoryManager()
        self.ai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.base_url = settings.LARAVEL_BASE_URL
        # LARAVEL_API_KEY is an optional override; fall back to the declared service token
        self.service_token = getattr(settings, "LARAVEL_API_KEY", None) or settings.LARAVEL_SERVICE_TOKEN
        self.timeout = 30
        
        # Initialize endpoint mapping
        self.endpoint_mapping = self._initialize_endpoint_mapping()
        
    def _initialize_endpoint_mapping(self) -> Dict[str, EndpointConfig]:
        """Initialize smart endpoint mapping based on business needs"""
        return {
            # Sales & Revenue Analytics
            "sales_analytics": EndpointConfig(
                endpoint="/api/admin/orders/stats",
                method="GET",
                prompt="Analyze sales performance with revenue trends, order patterns, and growth metrics. Focus on actionable insights for business decisions including revenue comparisons, order volume changes, and seasonal patterns.",
                filters=["date_from", "date_to", "status", "customer_id"],
                search_capability=False,
                search_params=[],
                query_type=QueryType.SALES_ANALYTICS
            ),
            
            # Product & Inventory Management
            "product_analytics": EndpointConfig(
                endpoint="/api/admin/products",
                method="GET",
                prompt="Analyze product performance, stock levels, and inventory optimization. Identify top performers, slow movers, and products needing attention. Include sales velocity, profit margins, and reorder recommendations.",
                filters=["category_id", "featured", "in_stock", "status", "sort_by", "sort_direction"],
                search_capability=True,
                search_params=["search", "category"],
                query_type=QueryType.PRODUCT_ANALYTICS
            ),
            
            # Customer Insights
            "customer_analytics": EndpointConfig(
                endpoint="/api/admin/users/stats",
                method="GET",
                prompt="Extract customer behavior patterns, segmentation data, and retention metrics for strategic planning. Focus on customer lifetime value, acquisition trends, and engagement patterns.",
                filters=["role", "status", "date_from", "date_to"],
                search_capability=True,
                search_params=["search", "email"],
                query_type=QueryType.CUSTOMER_ANALYTICS
            ),
            
            # Order Management
            "order_analytics": EndpointConfig(
                endpoint="/api/admin/orders",
                method="GET",
                prompt="Analyze order patterns, fulfillment efficiency, and customer satisfaction indicators. Include order value trends, processing times, and delivery performance.",
                filters=["status", "date_from", "date_to", "customer_id", "sort_by", "sort_direction"],
                search_capability=True,
                search_params=["search", "order_number", "customer_email"],
                query_type=QueryType.ORDER_ANALYTICS
            ),
            
            # Category Analysis
            "category_analytics": EndpointConfig(
                endpoint="/api/categories/tree",
                method="GET",
                prompt="Analyze category performance and product distribution for strategic merchandising decisions. Focus on category profitability, product mix, and optimization opportunities.",
                filters=["include_products_count", "hierarchy"],
                search_capability=True,
                search_params=["search"],
                query_type=QueryType.CATEGORY_ANALYTICS
            ),
            
            # Detailed Product Information
            "product_details": EndpointConfig(
                endpoint="/api/admin/products/{id}",
                method="GET",
                prompt="Get detailed product information including performance metrics, sales history, and inventory status. Use for specific product analysis and decision making.",
                filters=[],
                search_capability=False,
                search_params=[],
                query_type=QueryType.PRODUCT_ANALYTICS
            ),
            
            # Customer Details
            "customer_details": EndpointConfig(
                endpoint="/api/admin/users/{id}",
                method="GET",
                prompt="Get detailed customer information including purchase history, behavior patterns, and value metrics. Use for customer-specific analysis and personalized strategies.",
                filters=[],
                search_capability=False,
                search_params=[],
                query_type=QueryType.CUSTOMER_ANALYTICS
            ),
            
            # Order Details
            "order_details": EndpointConfig(
                endpoint="/api/admin/orders/{orderNumber}",
                method="GET",
                prompt="Get detailed order information including items, status, and customer details. Use for order-specific analysis and fulfillment management.",
                filters=[],
                search_capability=False,
                search_params=[],
                query_type=QueryType.ORDER_ANALYTICS
            ),
            
            # Dashboard Stats
            "dashboard_stats": EndpointConfig(
                endpoint="/api/admin/dashboard/stats",
                method="GET",
                prompt="Get comprehensive dashboard statistics including revenue, orders, customers, and products. Use for high-level business overview and KPI monitoring.",
                filters=[],
                search_capability=False,
                search_params=[],
                query_type=QueryType.SALES_ANALYTICS
            ),
            
            # Product Search
            "product_search": EndpointConfig(
                endpoint="/api/products/search",
                method="GET",
                prompt="Search for products with advanced filtering capabilities. Use when owner asks about specific products or product categories.",
                filters=["category_id", "min_price", "max_price", "sort_by", "sort_direction", "featured", "in_stock"],
                search_capability=True,
                search_params=["q"],
                query_type=QueryType.PRODUCT_ANALYTICS
            ),
            
            # Inventory Management
            "inventory_status": EndpointConfig(
                endpoint="/api/admin/products/stats",
                method="GET",
                prompt="Get inventory statistics including stock levels, out-of-stock items, and low stock alerts. Use for inventory management and procurement planning.",
                filters=[],
                search_capability=False,
                search_params=[],
                query_type=QueryType.INVENTORY_MANAGEMENT
            )
        }
    
    async def call_endpoint_with_smart_filtering(
        self, 
        endpoint_key: str, 
        ai_query: str, 
        user_id: str,
        explicit_filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Call Laravel endpoint with intelligent filtering based on AI query
        
        Args:
            endpoint_key: Key from endpoint mapping
            ai_query: Original user query
            user_id: Business owner ID
            explicit_filters: Any explicit filters to apply
            
        Returns:
            Processed data with AI insights
        """
        try:
            if endpoint_key not in self.endpoint_mapping:
                raise ValueError(f"Unknown endpoint key: {endpoint_key}")
            
            endpoint_config = self.endpoint_mapping[endpoint_key]
            
            # Parse AI query to extract filters
            parsed_filters = await self._parse_query_for_filters(ai_query, endpoint_config, user_id)
            
            # Merge with explicit filters
            final_filters = parsed_filters.copy()
            if explicit_filters:
                final_filters.update(explicit_filters)
            
            # Make API call to Laravel
            raw_response = await self._make_laravel_request(
                endpoint=endpoint_config.endpoint,
                method=endpoint_config.method,
                params=final_filters,
                user_id=user_id
            )
            
            # Process response with AI using smart prompting
            processed_data = await self._process_with_ai(
                raw_data=raw_response,
                prompt=endpoint_config.prompt,
                original_query=ai_query,
                user_id=user_id,
                endpoint_key=endpoint_key
            )
            
            # Track API usage for learning
            await self._track_api_usage(user_id, endpoint_key, ai_query, processed_data)
            
            return processed_data
            
        except Exception as e:
            logger.error(f"Failed to call endpoint {endpoint_key}: {str(e)}")
            await self._track_api_error(user_id, endpoint_key, ai_query, str(e))
            raise
    
    async def _parse_query_for_filters(
        self, 
        query: str, 
        endpoint_config: EndpointConfig, 
        user_id: str
    ) -> Dict[str, Any]:
        """Use AI to extract filters from natural language query"""
        try:
            # Get user context for personalized filtering
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            filter_prompt = f"""
            Extract filters from this business query: "{query}"
            
            Available filters for this endpoint: {endpoint_config.filters}
            Available search parameters: {endpoint_config.search_params}
            
            User's business context:
            - Business priorities: {context.business_settings.business_priorities}
            - Key metrics focus: {context.business_settings.key_metrics_focus}
            - Preferred data format: {context.business_settings.preferred_data_format}
            
            User's API preferences from notes:
            {context.notes.api_preferences}
            
            Extract and return JSON with:
            {{
                "filters": {{"key": "value"}},
                "search_terms": ["term1", "term2"],
                "date_ranges": {{"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}},
                "numeric_ranges": {{"min": 0, "max": 100}},
                "sort_preferences": {{"sort_by": "field", "sort_direction": "asc|desc"}},
                "context_hints": ["business_context_extracted"]
            }}
            
            Consider business context and user preferences when extracting filters.
            """
            
            response = await self.ai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": filter_prompt}],
                max_tokens=500,
                temperature=0.3
            )
            
            parsed_result = json.loads(response.choices[0].message.content)
            
            # Convert to flat filter dictionary
            filters = parsed_result.get("filters", {})
            
            # Add search terms if endpoint supports search
            if endpoint_config.search_capability and parsed_result.get("search_terms"):
                # Use the primary search parameter
                if endpoint_config.search_params:
                    search_param = endpoint_config.search_params[0]
                    filters[search_param] = " ".join(parsed_result["search_terms"])
            
            # Add date ranges
            date_ranges = parsed_result.get("date_ranges", {})
            if date_ranges.get("start"):
                filters["date_from"] = date_ranges["start"]
            if date_ranges.get("end"):
                filters["date_to"] = date_ranges["end"]
            
            # Add sort preferences
            sort_prefs = parsed_result.get("sort_preferences", {})
            if sort_prefs.get("sort_by"):
                filters["sort_by"] = sort_prefs["sort_by"]
            if sort_prefs.get("sort_direction"):
                filters["sort_direction"] = sort_prefs["sort_direction"]
            
            return filters
            
        except Exception as e:
            logger.error(f"Failed to parse query for filters: {str(e)}")
            return {}
    
    async def _make_laravel_request(
        self, 
        endpoint: str, 
        method: str, 
        params: Dict[str, Any],
        user_id: str
    ) -> Dict[str, Any]:
        """Make HTTP request to Laravel API"""
        try:
            url = f"{self.base_url}{endpoint}"
            headers = {
                "Authorization": f"Bearer {self.service_token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                if method.upper() == "GET":
                    response = await client.get(url, headers=headers, params=params)
                elif method.upper() == "POST":
                    response = await client.post(url, headers=headers, json=params)
                elif method.upper() == "PUT":
                    response = await client.put(url, headers=headers, json=params)
                elif method.upper() == "DELETE":
                    response = await client.delete(url, headers=headers, params=params)
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")
                
                response.raise_for_status()
                return response.json()
                
        except httpx.HTTPStatusError as e:
            logger.error(f"Laravel API HTTP error: {e.response.status_code} - {e.response.text}")
            raise
        except httpx.RequestError as e:
            logger.error(f"Laravel API request error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Laravel API call failed: {str(e)}")
            raise
    
    async def _process_with_ai(
        self,
        raw_data: Dict[str, Any],
        prompt: str,
        original_query: str,
        user_id: str,
        endpoint_key: str
    ) -> Dict[str, Any]:
        """Process Laravel API response with AI using smart prompting"""
        try:
            # Get user context for personalized processing
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            # Build processing prompt
            processing_prompt = f"""
            {prompt}
            
            Original user query: "{original_query}"
            
            User's business context:
            - Communication style: {context.owner_personality.communication_style}
            - Preferred response length: {context.owner_personality.response_preferences.length}
            - Business priorities: {context.business_settings.business_priorities}
            - Key metrics focus: {context.business_settings.key_metrics_focus}
            
            User's learned preferences from notes:
            {context.notes.learned_preferences}
            
            Raw data from Laravel API:
            {json.dumps(raw_data, indent=2, default=str)}
            
            Process this data according to the user's preferences and provide:
            1. A personalized response in their preferred style
            2. Key insights relevant to their business priorities
            3. Actionable recommendations
            4. Any alerts or important findings
            
            Format response as JSON:
            {{
                "response": "Main response text in user's preferred style",
                "key_insights": ["insight1", "insight2", "insight3"],
                "recommendations": ["rec1", "rec2", "rec3"],
                "alerts": ["alert1", "alert2"],
                "data_summary": {{"key": "value"}},
                "next_actions": ["action1", "action2"]
            }}
            
            Match the user's communication style and business focus.
            """
            
            response = await self.ai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": processing_prompt}],
                max_tokens=1500,
                temperature=0.4
            )
            
            processed_result = json.loads(response.choices[0].message.content)
            
            # Add metadata
            processed_result["metadata"] = {
                "endpoint_used": endpoint_key,
                "timestamp": datetime.now().isoformat(),
                "user_id": user_id,
                "original_query": original_query
            }
            
            return processed_result
            
        except Exception as e:
            logger.error(f"Failed to process with AI: {str(e)}")
            # Return basic processed data if AI processing fails
            return {
                "response": "Data retrieved successfully from Laravel API",
                "raw_data": raw_data,
                "error": f"AI processing failed: {str(e)}",
                "metadata": {
                    "endpoint_used": endpoint_key,
                    "timestamp": datetime.now().isoformat(),
                    "user_id": user_id,
                    "original_query": original_query
                }
            }
    
    async def _track_api_usage(
        self,
        user_id: str,
        endpoint_key: str,
        query: str,
        response_data: Dict[str, Any]
    ):
        """Track API usage for learning and optimization"""
        try:
            # Get current context
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            # Update endpoint usage frequency
            current_settings = context.business_settings.dict()
            endpoint_usage = current_settings.get("frequently_accessed_endpoints", {})
            endpoint_usage[endpoint_key] = endpoint_usage.get(endpoint_key, 0) + 1
            
            # Update business settings in memory
            await self.memory_manager.memory_manager.handle_message_interaction(
                user_id, 
                {
                    "role": "system",
                    "content": f"API usage tracked: {endpoint_key} used for query: {query}",
                    "intent": "api_usage_tracking",
                    "laravel_endpoints_used": [endpoint_key],
                    "data_accessed": list(response_data.keys())
                }
            )
            
        except Exception as e:
            logger.error(f"Failed to track API usage: {str(e)}")
    
    async def _track_api_error(
        self,
        user_id: str,
        endpoint_key: str,
        query: str,
        error: str
    ):
        """Track API errors for learning"""
        try:
            await self.memory_manager.handle_message_interaction(
                user_id,
                {
                    "role": "system",
                    "content": f"API error tracked: {endpoint_key} failed for query: {query}. Error: {error}",
                    "intent": "api_error_tracking",
                    "laravel_endpoints_used": [endpoint_key],
                    "data_accessed": []
                }
            )
            
        except Exception as e:
            logger.error(f"Failed to track API error: {str(e)}")
    
    async def determine_best_endpoint(self, query: str, user_id: str) -> Tuple[str, float]:
        """
        Determine the best endpoint for a given query using AI
        
        Returns:
            Tuple of (endpoint_key, confidence_score)
        """
        try:
            # Get user context for personalized endpoint selection
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            # Build endpoint selection prompt
            endpoint_descriptions = {}
            for key, config in self.endpoint_mapping.items():
                endpoint_descriptions[key] = {
                    "endpoint": config.endpoint,
                    "query_type": config.query_type.value,
                    "description": config.prompt[:100] + "..."
                }
            
            selection_prompt = f"""
            Determine the best Laravel API endpoint for this business query: "{query}"
            
            Available endpoints:
            {json.dumps(endpoint_descriptions, indent=2)}
            
            User's business context:
            - Business priorities: {context.business_settings.business_priorities}
            - Frequently used endpoints: {context.business_settings.frequently_accessed_endpoints}
            - API preferences from notes: {context.notes.api_preferences}
            
            Consider the user's query intent and their historical preferences.
            
            Return JSON:
            {{
                "best_endpoint": "endpoint_key",
                "confidence": 0.95,
                "reasoning": "Why this endpoint is best for the query",
                "alternative_endpoints": ["alt1", "alt2"]
            }}
            """
            
            response = await self.ai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": selection_prompt}],
                max_tokens=400,
                temperature=0.3
            )
            
            result = json.loads(response.choices[0].message.content)
            
            return result["best_endpoint"], result.get("confidence", 0.8)
            
        except Exception as e:
            logger.error(f"Failed to determine best endpoint: {str(e)}")
            # Return default endpoint
            return "dashboard_stats", 0.5
    
    async def get_endpoint_suggestions(self, query: str, user_id: str) -> List[Dict[str, Any]]:
        """Get multiple endpoint suggestions with confidence scores"""
        try:
            context = await self.memory_manager.get_context_for_ai(user_id)
            
            # Get all potential endpoints
            suggestions = []
            for key, config in self.endpoint_mapping.items():
                # Simple scoring based on query keywords and user preferences
                score = await self._calculate_endpoint_score(query, key, config, context)
                if score > 0.3:  # Only include reasonable matches
                    suggestions.append({
                        "endpoint_key": key,
                        "confidence": score,
                        "query_type": config.query_type.value,
                        "description": config.prompt[:100] + "..."
                    })
            
            # Sort by confidence
            suggestions.sort(key=lambda x: x["confidence"], reverse=True)
            
            return suggestions[:3]  # Return top 3
            
        except Exception as e:
            logger.error(f"Failed to get endpoint suggestions: {str(e)}")
            return []
    
    async def _calculate_endpoint_score(
        self,
        query: str,
        endpoint_key: str,
        config: EndpointConfig,
        context: Any
    ) -> float:
        """Calculate relevance score for an endpoint"""
        try:
            score = 0.0
            query_lower = query.lower()
            
            # Keywords matching
            if config.query_type == QueryType.SALES_ANALYTICS:
                keywords = ["sales", "revenue", "income", "profit", "earnings"]
                score += sum(0.2 for keyword in keywords if keyword in query_lower)
            
            elif config.query_type == QueryType.PRODUCT_ANALYTICS:
                keywords = ["product", "inventory", "stock", "item", "catalog"]
                score += sum(0.2 for keyword in keywords if keyword in query_lower)
            
            elif config.query_type == QueryType.CUSTOMER_ANALYTICS:
                keywords = ["customer", "user", "client", "buyer", "retention"]
                score += sum(0.2 for keyword in keywords if keyword in query_lower)
            
            elif config.query_type == QueryType.ORDER_ANALYTICS:
                keywords = ["order", "purchase", "transaction", "fulfillment"]
                score += sum(0.2 for keyword in keywords if keyword in query_lower)
            
            # User preference boost
            usage_count = context.business_settings.frequently_accessed_endpoints.get(endpoint_key, 0)
            score += min(usage_count * 0.1, 0.3)  # Max 0.3 boost from usage
            
            # Business priority alignment
            if any(priority in config.prompt.lower() for priority in context.business_settings.business_priorities):
                score += 0.2
            
            return min(score, 1.0)
            
        except Exception as e:
            logger.error(f"Failed to calculate endpoint score: {str(e)}")
            return 0.0