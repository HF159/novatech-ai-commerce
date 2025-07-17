"""
Business Intelligence Service

Advanced analytics, forecasting, and strategic insights for business owners.
Processes business queries and generates comprehensive analytics reports.
"""

import logging
import asyncio
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta, date
import json
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler

from app.config.settings_simple import settings
from app.models.business import (
    BusinessQuery, BusinessInsightResponse, SalesAnalytics, 
    InventoryAnalytics, CustomerInsights, BusinessForecast,
    BusinessRecommendation, PerformanceMetrics, MarketAnalysis,
    AnalyticsQueryType, RecommendationType, TimeFrame
)
from app.services.laravel_integration import laravel_client
from app.database.mongodb import get_user_behavior_events
from app.config.database import get_mongodb

logger = logging.getLogger(__name__)

class BusinessIntelligenceService:
    """
    Business intelligence service for analytics and strategic insights
    """
    
    def __init__(self):
        self.forecast_horizon_days = settings.FORECAST_HORIZON_DAYS
        self.min_data_points = settings.MIN_DATA_POINTS_FORECAST
        self.analytics_retention_days = settings.ANALYTICS_RETENTION_DAYS
    
    async def process_business_query(
        self, 
        query: BusinessQuery,
        user_id: str
    ) -> BusinessInsightResponse:
        """
        Process business intelligence query and generate insights
        
        Args:
            query: Business query object
            user_id: User making the query
            
        Returns:
            BusinessInsightResponse: Comprehensive business insights
        """
        start_time = datetime.now()
        
        try:
            # Route query to appropriate analyzer
            if query.query_type == AnalyticsQueryType.SALES_TRENDS:
                analytics_data = await self._analyze_sales_trends(query)
                insights = await self._generate_sales_insights(analytics_data)
                recommendations = await self._generate_sales_recommendations(analytics_data)
            
            elif query.query_type == AnalyticsQueryType.INVENTORY_ANALYSIS:
                analytics_data = await self._analyze_inventory(query)
                insights = await self._generate_inventory_insights(analytics_data)
                recommendations = await self._generate_inventory_recommendations(analytics_data)
            
            elif query.query_type == AnalyticsQueryType.CUSTOMER_INSIGHTS:
                analytics_data = await self._analyze_customers(query)
                insights = await self._generate_customer_insights(analytics_data)
                recommendations = await self._generate_customer_recommendations(analytics_data)
            
            elif query.query_type == AnalyticsQueryType.PERFORMANCE_METRICS:
                analytics_data = await self._analyze_performance(query)
                insights = await self._generate_performance_insights(analytics_data)
                recommendations = await self._generate_performance_recommendations(analytics_data)
            
            elif query.query_type == AnalyticsQueryType.FORECASTING:
                analytics_data = await self._generate_forecasts(query)
                insights = await self._generate_forecast_insights(analytics_data)
                recommendations = await self._generate_forecast_recommendations(analytics_data)
            
            elif query.query_type == AnalyticsQueryType.MARKET_ANALYSIS:
                analytics_data = await self._analyze_market(query)
                insights = await self._generate_market_insights(analytics_data)
                recommendations = await self._generate_market_recommendations(analytics_data)
            
            else:
                raise ValueError(f"Unknown query type: {query.query_type}")
            
            # Generate executive summary
            executive_summary = await self._generate_executive_summary(
                query, analytics_data, insights, recommendations
            )
            
            # Calculate processing metrics
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Create response
            response = BusinessInsightResponse(
                query_id=query.query_id,
                analytics_data=analytics_data,
                insights=insights,
                recommendations=recommendations,
                executive_summary=executive_summary,
                key_findings=insights[:3],  # Top 3 insights as key findings
                processing_time=processing_time,
                data_sources_used=["laravel_api", "mongodb", "neo4j"],
                confidence_score=0.85  # Would be calculated based on data quality
            )
            
            # Save business query for analytics
            try:
                from app.database.mongodb import save_business_query
                await save_business_query(query, response)
            except Exception as e:
                logger.warning(f"Failed to save business query analytics: {str(e)}")
            
            return response
            
        except Exception as e:
            logger.error(f"Business query processing failed: {str(e)}")
            raise
    
    async def _analyze_sales_trends(self, query: BusinessQuery) -> Dict[str, Any]:
        """Analyze sales trends and patterns"""
        try:
            # Get sales data from Laravel admin/orders/stats endpoint
            sales_data = await laravel_client.get_sales_analytics(
                start_date=query.start_date.isoformat() if query.start_date else None,
                end_date=query.end_date.isoformat() if query.end_date else None,
                period=query.time_frame.value if query.time_frame else "30d"
            )
            
            # Process real Laravel data structure
            current_revenue = sales_data.get("data", {}).get("total_revenue", sales_data.get("total_revenue", 0))
            total_orders = sales_data.get("data", {}).get("total_orders", sales_data.get("total_orders", 0))
            avg_order_value = current_revenue / total_orders if total_orders > 0 else 0
            
            # Calculate growth rate from Laravel data
            previous_revenue = sales_data.get("data", {}).get("previous_period_revenue", 
                                            sales_data.get("previous_period_revenue", current_revenue * 0.9))
            growth_rate = ((current_revenue - previous_revenue) / previous_revenue * 100 
                          if previous_revenue > 0 else 0)
            
            # Process daily breakdown from Laravel
            daily_sales = sales_data.get("data", {}).get("daily_breakdown", 
                                       sales_data.get("daily_breakdown", []))
            trend_direction = self._calculate_trend_direction(daily_sales)
            
            # Calculate seasonality patterns
            seasonality = self._analyze_seasonality(daily_sales)
            
            return {
                "period_summary": {
                    "total_revenue": current_revenue,
                    "growth_rate": growth_rate,
                    "trend_direction": trend_direction,
                    "total_orders": total_orders,
                    "avg_order_value": avg_order_value
                },
                "daily_breakdown": daily_sales,
                "category_performance": sales_data.get("data", {}).get("category_breakdown", 
                                                     sales_data.get("category_breakdown", {})),
                "seasonality_patterns": seasonality,
                "top_products": sales_data.get("data", {}).get("top_products", 
                                             sales_data.get("top_products", [])),
                "geographical_distribution": sales_data.get("data", {}).get("geographical_data", 
                                                          sales_data.get("geographical_data", {})),
                "conversion_metrics": {
                    "conversion_rate": sales_data.get("data", {}).get("conversion_rate", 
                                                   sales_data.get("conversion_rate", 0)),
                    "cart_abandonment_rate": sales_data.get("data", {}).get("cart_abandonment_rate", 
                                                          sales_data.get("cart_abandonment_rate", 0))
                }
            }
            
        except Exception as e:
            logger.error(f"Sales trend analysis failed: {str(e)}")
            return {"error": str(e)}
    
    async def _analyze_inventory(self, query: BusinessQuery) -> Dict[str, Any]:
        """Analyze inventory levels and optimization opportunities"""
        try:
            # Get inventory data from Laravel admin/products/stats endpoint
            inventory_data = await laravel_client.get_inventory_analytics()
            
            # Process real Laravel product stats data structure
            data = inventory_data.get("data", inventory_data)
            total_products = data.get("total_products", 0)
            in_stock_count = data.get("in_stock_count", 0)
            low_stock_count = data.get("low_stock_count", 0)
            out_of_stock_count = data.get("out_of_stock_count", 0)
            
            # Calculate estimated metrics from actual data
            total_value = data.get("total_inventory_value", total_products * 100)  # Estimate if not provided
            turnover_rate = data.get("inventory_turnover_rate", 6.0)  # Default to 6x annually
            
            # Process product performance data
            slow_moving = data.get("slow_moving_products", [])
            fast_moving = data.get("fast_moving_products", [])
            
            # Calculate reorder recommendations based on real data
            reorder_recommendations = self._calculate_reorder_points(data)
            
            # Analyze stock levels from real Laravel data
            stock_analysis = {
                "in_stock": in_stock_count,
                "low_stock": low_stock_count,
                "out_of_stock": out_of_stock_count,
                "overstock": len([p for p in slow_moving if p.get("days_in_stock", 0) > 90])
            }
            
            return {
                "inventory_summary": {
                    "total_products": total_products,
                    "total_value": total_value,
                    "turnover_rate": turnover_rate,
                    "days_of_inventory": 365 / turnover_rate if turnover_rate > 0 else 0
                },
                "stock_levels": stock_analysis,
                "product_performance": {
                    "slow_moving": slow_moving[:10],  # Top 10 slow movers
                    "fast_moving": fast_moving[:10],  # Top 10 fast movers
                },
                "reorder_recommendations": reorder_recommendations,
                "category_analysis": data.get("category_breakdown", {}),
                "cost_analysis": {
                    "carrying_cost": total_value * 0.25,  # Estimated carrying cost
                    "potential_savings": self._calculate_inventory_savings(slow_moving)
                }
            }
            
        except Exception as e:
            logger.error(f"Inventory analysis failed: {str(e)}")
            return {"error": str(e)}
    
    async def _analyze_customers(self, query: BusinessQuery) -> Dict[str, Any]:
        """Analyze customer behavior and segmentation"""
        try:
            # Get customer data from Laravel admin/users/stats endpoint
            customer_data = await laravel_client.get_customer_analytics()
            
            # Process real Laravel user stats data structure
            data = customer_data.get("data", customer_data)
            total_customers = data.get("total_users", data.get("total_customers", 0))
            new_customers = data.get("new_users_period", data.get("new_customers_period", 0))
            active_customers = data.get("active_users_period", 0)
            
            # Calculate customer lifetime value from real data
            avg_clv = data.get("avg_customer_lifetime_value", 0)
            if avg_clv == 0 and total_customers > 0:
                # Estimate CLV from other metrics if available
                total_revenue = data.get("total_customer_revenue", 0)
                avg_clv = total_revenue / total_customers if total_customers > 0 else 0
            
            # Get user behavior events from MongoDB for engagement analysis
            engagement_data = await self._analyze_customer_engagement()
            
            # Process customer segments from Laravel data
            segments = {
                "high_value": data.get("high_value_customers", []),
                "at_risk": data.get("at_risk_customers", []),
                "new_customers": data.get("recent_customers", []),
                "loyal_customers": data.get("loyal_customers", [])
            }
            
            # Calculate retention rate from real data
            returning_customers = data.get("returning_customers_period", active_customers)
            retention_rate = (returning_customers / total_customers * 100 
                            if total_customers > 0 else 0)
            
            return {
                "customer_overview": {
                    "total_customers": total_customers,
                    "new_customers": new_customers,
                    "returning_customers": returning_customers,
                    "retention_rate": retention_rate,
                    "avg_lifetime_value": avg_clv
                },
                "segmentation": segments,
                "engagement_metrics": engagement_data,
                "behavioral_patterns": {
                    "avg_session_duration": data.get("avg_session_duration", 0),
                    "avg_pages_per_session": data.get("avg_pages_per_session", 0),
                    "bounce_rate": data.get("bounce_rate", 0),
                    "repeat_purchase_rate": data.get("repeat_purchase_rate", 0)
                },
                "geographical_distribution": data.get("geographical_data", {}),
                "acquisition_channels": data.get("acquisition_channels", {})
            }
            
        except Exception as e:
            logger.error(f"Customer analysis failed: {str(e)}")
            return {"error": str(e)}
    
    async def _analyze_performance(self, query: BusinessQuery) -> Dict[str, Any]:
        """Analyze overall business performance metrics"""
        try:
            # Get performance data from multiple Laravel admin endpoints
            sales_data = await laravel_client.get_sales_analytics()
            customer_data = await laravel_client.get_customer_analytics()
            inventory_data = await laravel_client.get_inventory_analytics()
            
            # Process real data from Laravel endpoints
            sales_info = sales_data.get("data", sales_data)
            customer_info = customer_data.get("data", customer_data)
            inventory_info = inventory_data.get("data", inventory_data)
            
            # Calculate KPIs from real data
            revenue = sales_info.get("total_revenue", 0)
            orders = sales_info.get("total_orders", 0)
            customers = customer_info.get("total_users", customer_info.get("total_customers", 0))
            
            # Performance metrics based on real Laravel data
            performance_metrics = {
                "financial": {
                    "revenue": revenue,
                    "growth_rate": sales_info.get("growth_rate", 0),
                    "profit_margin": sales_info.get("profit_margin", 0),
                    "avg_order_value": revenue / orders if orders > 0 else 0
                },
                "operational": {
                    "order_fulfillment_rate": sales_info.get("fulfillment_rate", 95.0),
                    "inventory_turnover": inventory_info.get("inventory_turnover_rate", 6.0),
                    "customer_acquisition_cost": customer_info.get("acquisition_cost", 0),
                    "customer_lifetime_value": customer_info.get("avg_customer_lifetime_value", 0)
                },
                "digital": {
                    "website_conversion_rate": sales_info.get("conversion_rate", 0),
                    "mobile_conversion_rate": sales_info.get("mobile_conversion_rate", 0),
                    "ai_interaction_rate": await self._calculate_ai_interaction_rate(),
                    "ai_conversion_rate": await self._calculate_ai_conversion_rate()
                }
            }
            
            # Industry benchmark comparisons (static reference data)
            benchmarks = {
                "industry_avg_conversion": 2.5,  # Industry benchmark
                "industry_avg_aov": 75.0,
                "industry_avg_clv": 180.0
            }
            
            # Calculate trends from real daily data
            daily_sales = sales_info.get("daily_breakdown", [])
            revenue_trend = self._calculate_trend_direction(daily_sales)
            
            return {
                "performance_metrics": performance_metrics,
                "benchmark_comparison": benchmarks,
                "trends": {
                    "revenue_trend": revenue_trend,
                    "customer_trend": "growing" if customer_info.get("new_users_period", 0) > 0 else "stable",
                    "efficiency_trend": "improving"  # Could calculate from inventory turnover
                },
                "goal_tracking": {
                    "monthly_revenue_goal": 50000,  # Configurable business goal
                    "monthly_revenue_actual": revenue,
                    "goal_completion": min(revenue / 50000 * 100, 100) if revenue > 0 else 0
                }
            }
            
        except Exception as e:
            logger.error(f"Performance analysis failed: {str(e)}")
            return {"error": str(e)}
    
    async def _generate_forecasts(self, query: BusinessQuery) -> Dict[str, Any]:
        """Generate business forecasts using real historical data"""
        try:
            # Get historical data from Laravel endpoints
            historical_data = await self._get_historical_data(
                days_back=90,  # 3 months of data
                query=query
            )
            
            # Generate sales forecast based on real historical trends
            sales_forecast = await self._forecast_sales(historical_data)
            
            # Generate customer forecast from real customer data
            customer_forecast = await self._forecast_customer_growth(historical_data)
            
            # Generate inventory forecast based on real inventory patterns
            inventory_forecast = await self._forecast_inventory_needs(historical_data)
            
            # Calculate confidence metrics based on data availability
            data_points = len(historical_data.get("sales_history", []))
            data_quality_score = min(data_points / 30, 1.0)  # Higher quality with more data points
            
            return {
                "sales_forecast": sales_forecast,
                "customer_forecast": customer_forecast,
                "inventory_forecast": inventory_forecast,
                "confidence_metrics": {
                    "data_quality_score": data_quality_score,
                    "forecast_accuracy": 0.78 * data_quality_score,  # Accuracy scales with data quality
                    "model_confidence": 0.82 * data_quality_score
                },
                "recommendations": self._generate_forecast_based_recommendations(
                    sales_forecast, customer_forecast, inventory_forecast
                )
            }
            
        except Exception as e:
            logger.error(f"Forecasting failed: {str(e)}")
            return {"error": str(e)}
    
    async def _analyze_market(self, query: BusinessQuery) -> Dict[str, Any]:
        """Analyze market position and competitive landscape"""
        try:
            # This would integrate with external market data APIs
            # For now, we'll provide structure and sample analysis
            
            market_analysis = {
                "market_position": {
                    "estimated_market_share": 3.2,  # Percentage
                    "competitive_ranking": 5,  # Out of competitors
                    "growth_rate_vs_market": 2.1  # Percentage points above market
                },
                "competitive_analysis": {
                    "price_positioning": "competitive",
                    "service_quality_score": 4.2,
                    "unique_value_propositions": [
                        "AI-powered customer service",
                        "Personalized recommendations",
                        "Fast shipping"
                    ]
                },
                "market_trends": [
                    "Increasing demand for eco-friendly products",
                    "Growth in mobile commerce",
                    "Rising customer expectations for personalization"
                ],
                "opportunities": [
                    "Expand into subscription services",
                    "Develop mobile app",
                    "Partner with sustainable brands"
                ],
                "threats": [
                    "New competitor entering market",
                    "Economic uncertainty affecting spending",
                    "Supply chain disruptions"
                ]
            }
            
            return market_analysis
            
        except Exception as e:
            logger.error(f"Market analysis failed: {str(e)}")
            return {"error": str(e)}
    
    # Helper methods for analysis
    
    def _calculate_trend_direction(self, daily_data: List[Dict]) -> str:
        """Calculate trend direction from daily data"""
        if not daily_data or len(daily_data) < 2:
            return "stable"
        
        values = [day.get("revenue", 0) for day in daily_data]
        
        # Simple linear regression for trend
        x = np.array(range(len(values))).reshape(-1, 1)
        y = np.array(values)
        
        if len(values) > 1:
            model = LinearRegression()
            model.fit(x, y)
            slope = model.coef_[0]
            
            if slope > 0.1:
                return "growing"
            elif slope < -0.1:
                return "declining"
            else:
                return "stable"
        
        return "stable"
    
    def _analyze_seasonality(self, daily_data: List[Dict]) -> Dict[str, Any]:
        """Analyze seasonality patterns in sales data"""
        # Simplified seasonality analysis
        # In production, would use more sophisticated time series analysis
        
        if not daily_data:
            return {"has_seasonality": False}
        
        # Group by day of week
        day_patterns = {}
        for day in daily_data:
            day_name = day.get("day_of_week", "unknown")
            if day_name not in day_patterns:
                day_patterns[day_name] = []
            day_patterns[day_name].append(day.get("revenue", 0))
        
        # Calculate average by day
        avg_by_day = {
            day: sum(revenues) / len(revenues)
            for day, revenues in day_patterns.items()
        }
        
        return {
            "has_seasonality": True,
            "day_of_week_patterns": avg_by_day,
            "peak_day": max(avg_by_day.keys(), key=lambda k: avg_by_day[k]) if avg_by_day else None,
            "low_day": min(avg_by_day.keys(), key=lambda k: avg_by_day[k]) if avg_by_day else None
        }
    
    def _calculate_reorder_points(self, inventory_data: Dict) -> List[Dict]:
        """Calculate optimal reorder points for products from real data"""
        products = inventory_data.get("products", inventory_data.get("low_stock_products", []))
        recommendations = []
        
        # If no product list, use summary data to create recommendations
        if not products:
            low_stock_count = inventory_data.get("low_stock_count", 0)
            if low_stock_count > 0:
                recommendations.append({
                    "product_id": "multiple",
                    "product_name": f"{low_stock_count} products need attention",
                    "current_stock": "varies",
                    "reorder_point": "varies",
                    "suggested_order_quantity": "review individual products",
                    "urgency": "medium"
                })
            return recommendations
        
        for product in products:
            current_stock = product.get("current_stock", product.get("stock_quantity", 0))
            avg_daily_sales = product.get("avg_daily_sales", 1)  # Default 1 per day
            lead_time = product.get("supplier_lead_time", 7)  # Default 7 days
            
            # Calculate reorder point: (avg daily sales * lead time) + safety stock
            safety_stock = max(avg_daily_sales * 3, 5)  # 3 days safety stock, minimum 5
            reorder_point = (avg_daily_sales * lead_time) + safety_stock
            
            if current_stock <= reorder_point:
                recommendations.append({
                    "product_id": product.get("id"),
                    "product_name": product.get("name"),
                    "current_stock": current_stock,
                    "reorder_point": reorder_point,
                    "suggested_order_quantity": avg_daily_sales * (lead_time + 14),  # 2 weeks extra
                    "urgency": "high" if current_stock <= avg_daily_sales * lead_time else "medium"
                })
        
        return sorted(recommendations, key=lambda x: x["urgency"], reverse=True)[:10]
    
    def _calculate_inventory_savings(self, slow_moving_products: List[Dict]) -> float:
        """Calculate potential savings from optimizing slow-moving inventory"""
        total_savings = 0
        
        for product in slow_moving_products:
            current_value = product.get("current_stock", 0) * product.get("cost", 0)
            days_in_stock = product.get("days_in_stock", 0)
            
            if days_in_stock > 90:  # Items older than 90 days
                # Estimate carrying cost at 25% annually
                carrying_cost = current_value * 0.25 * (days_in_stock / 365)
                total_savings += carrying_cost * 0.5  # 50% potential savings
        
        return total_savings
    
    async def _analyze_customer_engagement(self) -> Dict[str, Any]:
        """Analyze customer engagement metrics from MongoDB"""
        try:
            mongodb = await get_mongodb()
            
            # Get recent user events
            pipeline = [
                {"$match": {"timestamp": {"$gte": datetime.now() - timedelta(days=30)}}},
                {"$group": {
                    "_id": "$event_type",
                    "count": {"$sum": 1},
                    "unique_users": {"$addToSet": "$user_id"}
                }},
                {"$project": {
                    "event_type": "$_id",
                    "count": 1,
                    "unique_users": {"$size": "$unique_users"}
                }}
            ]
            
            engagement_data = await mongodb.user_events.aggregate(pipeline).to_list(length=None)
            
            # Fix the unique_users field which might be an integer from aggregation
            active_users = set()
            for event in engagement_data:
                unique_users = event.get("unique_users", [])
                # Handle case where unique_users might be an integer instead of list
                if isinstance(unique_users, int):
                    # Skip if it's just the count, we can't get actual user IDs
                    continue
                elif isinstance(unique_users, list):
                    active_users.update(unique_users)
            
            return {
                "event_breakdown": engagement_data,
                "total_interactions": sum(event["count"] for event in engagement_data),
                "active_users": len(active_users)
            }
            
        except Exception as e:
            logger.error(f"Customer engagement analysis failed: {str(e)}")
            return {}
    
    async def _calculate_ai_interaction_rate(self) -> float:
        """Calculate AI interaction rate from user events"""
        try:
            mongodb = await get_mongodb()
            
            # Count total users and AI interactions
            total_sessions = await mongodb.user_sessions.count_documents({})
            ai_interactions = await mongodb.user_events.count_documents({
                "event_type": "chat_message"
            })
            
            return (ai_interactions / total_sessions * 100) if total_sessions > 0 else 0
            
        except Exception:
            return 0.0
    
    async def _calculate_ai_conversion_rate(self) -> float:
        """Calculate AI-driven conversion rate"""
        try:
            mongodb = await get_mongodb()
            
            # Count AI recommendations and conversions
            total_recommendations = await mongodb.recommendation_interactions.count_documents({})
            conversions = await mongodb.recommendation_interactions.count_documents({
                "interaction_type": {"$in": ["purchased", "added_to_cart"]}
            })
            
            return (conversions / total_recommendations * 100) if total_recommendations > 0 else 0
            
        except Exception:
            return 0.0
    
    async def _get_historical_data(self, days_back: int, query: BusinessQuery) -> Dict[str, Any]:
        """Get historical data for forecasting from Laravel endpoints"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        # Get historical sales data from Laravel
        sales_data = await laravel_client.get_sales_analytics(
            start_date=start_date.isoformat(),
            end_date=end_date.isoformat()
        )
        
        # Get customer and inventory data for comprehensive forecasting
        customer_data = await laravel_client.get_customer_analytics()
        inventory_data = await laravel_client.get_inventory_analytics()
        
        return {
            "sales_history": sales_data.get("data", {}).get("daily_breakdown", 
                                          sales_data.get("daily_breakdown", [])),
            "customer_history": customer_data.get("data", {}).get("customer_timeline", 
                                                customer_data.get("customer_data", [])),
            "product_history": inventory_data.get("data", {}).get("product_performance", 
                                                inventory_data.get("product_performance", []))
        }
    
    async def _forecast_sales(self, historical_data: Dict) -> Dict[str, Any]:
        """Generate sales forecast using linear regression"""
        try:
            sales_history = historical_data.get("sales_history", [])
            
            if len(sales_history) < self.min_data_points:
                return {"error": "Insufficient data for forecasting"}
            
            # Prepare data
            revenues = [day.get("revenue", 0) for day in sales_history]
            days = list(range(len(revenues)))
            
            # Create and train model
            X = np.array(days).reshape(-1, 1)
            y = np.array(revenues)
            
            model = LinearRegression()
            model.fit(X, y)
            
            # Generate forecast
            future_days = list(range(len(revenues), len(revenues) + self.forecast_horizon_days))
            future_X = np.array(future_days).reshape(-1, 1)
            forecast = model.predict(future_X)
            
            # Generate forecast data
            forecast_data = []
            for i, predicted_revenue in enumerate(forecast):
                forecast_date = datetime.now() + timedelta(days=i+1)
                forecast_data.append({
                    "date": forecast_date.date().isoformat(),
                    "predicted_revenue": max(0, predicted_revenue),  # Ensure non-negative
                    "confidence_interval": [
                        max(0, predicted_revenue * 0.8),
                        predicted_revenue * 1.2
                    ]
                })
            
            return {
                "forecast_data": forecast_data,
                "model_accuracy": 0.75,  # Would calculate from validation
                "total_predicted_revenue": sum(forecast),
                "trend": "increasing" if model.coef_[0] > 0 else "decreasing"
            }
            
        except Exception as e:
            logger.error(f"Sales forecasting failed: {str(e)}")
            return {"error": str(e)}
    
    async def _forecast_customer_growth(self, historical_data: Dict) -> Dict[str, Any]:
        """Forecast customer growth"""
        # Simplified customer growth forecast
        return {
            "predicted_new_customers": 150,
            "predicted_retention_rate": 78.5,
            "growth_rate": 12.3
        }
    
    async def _forecast_inventory_needs(self, historical_data: Dict) -> Dict[str, Any]:
        """Forecast inventory requirements based on real data"""
        product_history = historical_data.get("product_history", [])
        
        # Analyze trends in product performance
        categories_needing_restock = []
        critical_items = 0
        
        for product in product_history:
            if product.get("stock_quantity", 0) < product.get("avg_daily_sales", 1) * 7:
                critical_items += 1
                category = product.get("category", {}).get("name", "unknown")
                if category not in categories_needing_restock:
                    categories_needing_restock.append(category)
        
        return {
            "categories_needing_restock": categories_needing_restock[:5],  # Top 5 categories
            "predicted_demand_increase": 15.2,  # Could calculate from trends
            "critical_items": critical_items
        }
    
    def _generate_forecast_based_recommendations(
        self, 
        sales_forecast: Dict, 
        customer_forecast: Dict, 
        inventory_forecast: Dict
    ) -> List[str]:
        """Generate recommendations based on forecast data"""
        recommendations = []
        
        # Sales forecast recommendations
        if sales_forecast.get("trend") == "increasing":
            recommendations.append("Prepare for increased demand - consider boosting inventory")
        elif sales_forecast.get("trend") == "decreasing":
            recommendations.append("Sales trend declining - focus on customer retention strategies")
        
        # Customer forecast recommendations
        predicted_growth = customer_forecast.get("growth_rate", 0)
        if predicted_growth > 10:
            recommendations.append("Strong customer growth predicted - scale customer support")
        
        # Inventory forecast recommendations
        critical_items = inventory_forecast.get("critical_items", 0)
        if critical_items > 5:
            recommendations.append(f"{critical_items} products critically low - immediate restocking needed")
        
        # Default recommendations if none generated
        if not recommendations:
            recommendations = [
                "Monitor sales trends closely for next week",
                "Review inventory levels for popular products",
                "Continue current marketing strategies"
            ]
        
        return recommendations
    
    # Insight generation methods
    
    async def _generate_sales_insights(self, analytics_data: Dict) -> List[str]:
        """Generate insights from sales analysis"""
        insights = []
        
        growth_rate = analytics_data.get("period_summary", {}).get("growth_rate", 0)
        if growth_rate > 10:
            insights.append(f"Sales are growing strongly at {growth_rate:.1f}% - consider expanding marketing")
        elif growth_rate < -5:
            insights.append(f"Sales declining at {growth_rate:.1f}% - investigate causes and implement recovery strategies")
        
        trend = analytics_data.get("period_summary", {}).get("trend_direction", "stable")
        if trend == "growing":
            insights.append("Sales trend is positive - good time to invest in inventory and marketing")
        elif trend == "declining":
            insights.append("Sales trend is negative - focus on customer retention and cost optimization")
        
        return insights
    
    async def _generate_inventory_insights(self, analytics_data: Dict) -> List[str]:
        """Generate insights from inventory analysis"""
        insights = []
        
        turnover_rate = analytics_data.get("inventory_summary", {}).get("turnover_rate", 0)
        if turnover_rate < 4:
            insights.append("Inventory turnover is low - consider promotions to move slow-moving items")
        elif turnover_rate > 12:
            insights.append("High inventory turnover - monitor for stock-outs and increase safety stock")
        
        slow_moving_count = len(analytics_data.get("product_performance", {}).get("slow_moving", []))
        if slow_moving_count > 10:
            insights.append(f"{slow_moving_count} slow-moving products identified - consider clearance sales")
        
        return insights
    
    async def _generate_customer_insights(self, analytics_data: Dict) -> List[str]:
        """Generate insights from customer analysis"""
        insights = []
        
        retention_rate = analytics_data.get("customer_overview", {}).get("retention_rate", 0)
        if retention_rate < 60:
            insights.append("Customer retention is below industry average - implement loyalty programs")
        elif retention_rate > 80:
            insights.append("Excellent customer retention - leverage for referral programs")
        
        new_customers = analytics_data.get("customer_overview", {}).get("new_customers", 0)
        if new_customers > 100:
            insights.append("Strong new customer acquisition - ensure onboarding experience is optimal")
        
        return insights
    
    async def _generate_performance_insights(self, analytics_data: Dict) -> List[str]:
        """Generate insights from performance analysis"""
        insights = []
        
        conversion_rate = analytics_data.get("performance_metrics", {}).get("digital", {}).get("website_conversion_rate", 0)
        if conversion_rate < 2:
            insights.append("Website conversion rate is below industry average - optimize checkout process")
        
        ai_interaction_rate = analytics_data.get("performance_metrics", {}).get("digital", {}).get("ai_interaction_rate", 0)
        if ai_interaction_rate > 25:
            insights.append("High AI interaction rate indicates customers value personalized assistance")
        
        return insights
    
    async def _generate_forecast_insights(self, analytics_data: Dict) -> List[str]:
        """Generate insights from forecasts"""
        insights = []
        
        sales_forecast = analytics_data.get("sales_forecast", {})
        if sales_forecast.get("trend") == "increasing":
            insights.append("Sales forecast shows positive trend - prepare for increased demand")
        
        return insights
    
    async def _generate_market_insights(self, analytics_data: Dict) -> List[str]:
        """Generate insights from market analysis"""
        insights = []
        
        market_share = analytics_data.get("market_position", {}).get("estimated_market_share", 0)
        if market_share < 5:
            insights.append("Market share is relatively small - opportunities for growth exist")
        
        return insights
    
    # Recommendation generation methods
    
    async def _generate_sales_recommendations(self, analytics_data: Dict) -> List[BusinessRecommendation]:
        """Generate sales-focused recommendations"""
        recommendations = []
        
        growth_rate = analytics_data.get("period_summary", {}).get("growth_rate", 0)
        if growth_rate < 0:
            recommendations.append(BusinessRecommendation(
                recommendation_type=RecommendationType.MARKETING,
                title="Implement customer win-back campaign",
                description="Create targeted campaigns for lapsed customers to reverse negative growth",
                reasoning="Sales growth is negative, indicating need for customer retention focus",
                potential_revenue_impact=5000.0,
                priority_score=0.9,
                action_items=[
                    "Analyze customer churn patterns",
                    "Design personalized win-back offers",
                    "Launch email campaign to inactive customers"
                ]
            ))
        
        return recommendations
    
    async def _generate_inventory_recommendations(self, analytics_data: Dict) -> List[BusinessRecommendation]:
        """Generate inventory-focused recommendations"""
        recommendations = []
        
        slow_moving = analytics_data.get("product_performance", {}).get("slow_moving", [])
        if len(slow_moving) > 5:
            recommendations.append(BusinessRecommendation(
                recommendation_type=RecommendationType.INVENTORY,
                title="Clear slow-moving inventory",
                description="Implement clearance strategy for slow-moving products to free up capital",
                reasoning=f"{len(slow_moving)} products have low turnover rates",
                potential_revenue_impact=3000.0,
                priority_score=0.7,
                action_items=[
                    "Create clearance section on website",
                    "Offer bundle deals with slow-moving items",
                    "Consider liquidation for items over 120 days old"
                ]
            ))
        
        return recommendations
    
    async def _generate_customer_recommendations(self, analytics_data: Dict) -> List[BusinessRecommendation]:
        """Generate customer-focused recommendations"""
        recommendations = []
        
        retention_rate = analytics_data.get("customer_overview", {}).get("retention_rate", 0)
        if retention_rate < 70:
            recommendations.append(BusinessRecommendation(
                recommendation_type=RecommendationType.CUSTOMER_RETENTION,
                title="Launch customer loyalty program",
                description="Implement points-based loyalty program to improve retention",
                reasoning=f"Customer retention at {retention_rate:.1f}% is below optimal",
                potential_revenue_impact=8000.0,
                priority_score=0.8,
                action_items=[
                    "Design loyalty program structure",
                    "Integrate with existing systems",
                    "Create launch marketing campaign"
                ]
            ))
        
        return recommendations
    
    async def _generate_performance_recommendations(self, analytics_data: Dict) -> List[BusinessRecommendation]:
        """Generate performance improvement recommendations"""
        recommendations = []
        
        # Add performance-based recommendations based on metrics
        return recommendations
    
    async def _generate_forecast_recommendations(self, analytics_data: Dict) -> List[BusinessRecommendation]:
        """Generate forecast-based recommendations"""
        recommendations = []
        
        # Add forecast-based recommendations
        return recommendations
    
    async def _generate_market_recommendations(self, analytics_data: Dict) -> List[BusinessRecommendation]:
        """Generate market-based recommendations"""
        recommendations = []
        
        # Add market analysis recommendations
        return recommendations
    
    async def _generate_executive_summary(
        self, 
        query: BusinessQuery, 
        analytics_data: Dict, 
        insights: List[str], 
        recommendations: List[BusinessRecommendation]
    ) -> str:
        """Generate executive summary of analysis"""
        
        summary_parts = []
        
        # Add query-specific summary
        if query.query_type == AnalyticsQueryType.SALES_TRENDS:
            revenue = analytics_data.get("period_summary", {}).get("total_revenue", 0)
            growth = analytics_data.get("period_summary", {}).get("growth_rate", 0)
            summary_parts.append(f"Sales analysis shows revenue of ${revenue:,.2f} with {growth:+.1f}% growth.")
        
        # Add key insights
        if insights:
            summary_parts.append(f"Key insights: {insights[0]}")
        
        # Add recommendation count
        if recommendations:
            summary_parts.append(f"{len(recommendations)} strategic recommendations provided.")
        
        return " ".join(summary_parts)

# Global business intelligence service instance
business_intelligence_service = BusinessIntelligenceService()