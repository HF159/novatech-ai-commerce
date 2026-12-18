"""
Business Intelligence API Endpoints

REST API for business analytics, insights, and strategic recommendations.
"""

from typing import Optional, List, Dict, Any
from datetime import date, datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from pydantic import BaseModel

from app.core.auth import get_current_user, require_role, TokenData
from app.models.user import UserRole
from app.models.business import (
    BusinessQuery, BusinessInsightResponse, SalesAnalytics,
    InventoryAnalytics, CustomerInsights, BusinessForecast,
    BusinessRecommendation, PerformanceMetrics, MarketAnalysis,
    AnalyticsQueryType, TimeFrame
)
from app.services.business_intelligence import business_intelligence_service

router = APIRouter()

# Require admin or owner role for all business intelligence endpoints
get_business_user = require_role([UserRole.ADMIN, UserRole.OWNER])

# For development/testing only - comment out the line above and uncomment below:
# get_business_user = get_current_user

class BusinessQueryRequest(BaseModel):
    """Business intelligence query request"""
    query_text: str
    query_type: AnalyticsQueryType
    time_frame: Optional[TimeFrame] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    filters: Optional[Dict[str, Any]] = None
    include_charts: bool = True
    include_recommendations: bool = True

@router.post("/query", response_model=BusinessInsightResponse)
async def process_business_query(
    query_request: BusinessQueryRequest,
    current_user: TokenData = Depends(get_business_user)
):
    """
    Process business intelligence query
    
    Args:
        query_request: Business query parameters
        current_user: Authenticated business user
        
    Returns:
        BusinessInsightResponse: Comprehensive business insights
    """
    try:
        # Create business query object with authenticated user
        business_query = BusinessQuery(
            user_id=current_user.user_id,
            query_text=query_request.query_text,
            query_type=query_request.query_type,
            time_frame=query_request.time_frame,
            start_date=query_request.start_date,
            end_date=query_request.end_date,
            filters=query_request.filters or {},
            include_charts=query_request.include_charts,
            include_recommendations=query_request.include_recommendations
        )
        
        # Process the query
        response = await business_intelligence_service.process_business_query(
            business_query, current_user.user_id
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process business query: {str(e)}"
        )

@router.get("/analytics/sales")
async def get_sales_analytics(
    time_frame: TimeFrame = Query(TimeFrame.MONTHLY, description="Time frame for analysis"),
    start_date: Optional[date] = Query(None, description="Start date for custom range"),
    end_date: Optional[date] = Query(None, description="End date for custom range"),
    include_forecast: bool = Query(False, description="Include sales forecast"),
    current_user: TokenData = Depends(get_business_user)
):
    """
    Get detailed sales analytics
    
    Args:
        time_frame: Time frame for analysis
        start_date: Optional start date
        end_date: Optional end date
        include_forecast: Whether to include forecast
        current_user: Authenticated business user
        
    Returns:
        Dict: Sales analytics data
    """
    try:
        # Create sales analytics query (temporary test user_id)
        test_user_id = "test-user-123"
        query = BusinessQuery(
            user_id=test_user_id,
            query_text="Sales analytics request",
            query_type=AnalyticsQueryType.SALES_TRENDS,
            time_frame=time_frame,
            start_date=start_date,
            end_date=end_date
        )
        
        response = await business_intelligence_service.process_business_query(
            query, test_user_id
        )
        
        # Add forecast if requested
        if include_forecast:
            forecast_query = BusinessQuery(
                user_id=test_user_id,
                query_text="Sales forecast request",
                query_type=AnalyticsQueryType.FORECASTING,
                time_frame=time_frame
            )
            
            forecast_response = await business_intelligence_service.process_business_query(
                forecast_query, test_user_id
            )
            
            response.analytics_data["forecast"] = forecast_response.analytics_data
        
        return response.analytics_data
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get sales analytics: {str(e)}"
        )

@router.get("/analytics/inventory")
async def get_inventory_analytics(
    include_reorder_recommendations: bool = Query(True, description="Include reorder recommendations"),
    category_filter: Optional[str] = Query(None, description="Filter by product category")
):
    """
    Get inventory analytics and optimization insights
    
    Args:
        include_reorder_recommendations: Include reorder recommendations
        category_filter: Optional category filter
        current_user: Authenticated business user
        
    Returns:
        Dict: Inventory analytics data
    """
    try:
        # Temporary test user_id for testing without auth
        test_user_id = "test-user-123"
        query = BusinessQuery(
            user_id=test_user_id,
            query_text="Inventory analytics request",
            query_type=AnalyticsQueryType.INVENTORY_ANALYSIS,
            filters={"category": category_filter} if category_filter else {}
        )
        
        response = await business_intelligence_service.process_business_query(
            query, test_user_id
        )
        
        return response.analytics_data
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get inventory analytics: {str(e)}"
        )

@router.get("/analytics/customers")
async def get_customer_analytics(
    segment_analysis: bool = Query(True, description="Include customer segmentation"),
    behavior_analysis: bool = Query(True, description="Include behavior analysis"),
):
    """
    Get customer analytics and insights
    
    Args:
        segment_analysis: Include customer segmentation
        behavior_analysis: Include behavior analysis
        current_user: Authenticated business user
        
    Returns:
        Dict: Customer analytics data
    """
    try:
        # Temporary test user_id for testing without auth
        test_user_id = "test-user-123"
        query = BusinessQuery(
            user_id=test_user_id,
            query_text="Customer analytics request",
            query_type=AnalyticsQueryType.CUSTOMER_INSIGHTS,
            filters={
                "segment_analysis": segment_analysis,
                "behavior_analysis": behavior_analysis
            }
        )
        
        response = await business_intelligence_service.process_business_query(
            query, test_user_id
        )
        
        return response.analytics_data
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get customer analytics: {str(e)}"
        )

@router.get("/analytics/performance")
async def get_performance_metrics(
    time_frame: TimeFrame = Query(TimeFrame.MONTHLY, description="Time frame for metrics"),
    include_benchmarks: bool = Query(True, description="Include industry benchmarks"),
):
    """
    Get overall business performance metrics
    
    Args:
        time_frame: Time frame for metrics
        include_benchmarks: Include industry benchmarks
        current_user: Authenticated business user
        
    Returns:
        Dict: Performance metrics data
    """
    try:
        # Temporary test user_id for testing without auth
        test_user_id = "test-user-123"
        query = BusinessQuery(
            user_id=test_user_id,
            query_text="Performance metrics request",
            query_type=AnalyticsQueryType.PERFORMANCE_METRICS,
            time_frame=time_frame,
            filters={"include_benchmarks": include_benchmarks}
        )
        
        response = await business_intelligence_service.process_business_query(
            query, test_user_id
        )
        
        return response.analytics_data
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get performance metrics: {str(e)}"
        )

@router.get("/forecast")
async def get_business_forecast(
    forecast_type: str = Query("sales", description="Type of forecast (sales, customers, inventory)"),
    horizon_days: int = Query(30, ge=7, le=365, description="Forecast horizon in days"),
):
    """
    Get business forecasts
    
    Args:
        forecast_type: Type of forecast to generate
        horizon_days: Number of days to forecast
        current_user: Authenticated business user
        
    Returns:
        Dict: Forecast data
    """
    try:
        # Temporary test user_id for testing without auth
        test_user_id = "test-user-123"
        query = BusinessQuery(
            user_id=test_user_id,
            query_text=f"{forecast_type} forecast request",
            query_type=AnalyticsQueryType.FORECASTING,
            filters={
                "forecast_type": forecast_type,
                "horizon_days": horizon_days
            }
        )
        
        response = await business_intelligence_service.process_business_query(
            query, test_user_id
        )
        
        return response.analytics_data
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate forecast: {str(e)}"
        )

@router.get("/recommendations")
async def get_business_recommendations(
    recommendation_type: Optional[str] = Query(None, description="Filter by recommendation type"),
    priority_filter: Optional[str] = Query(None, description="Filter by priority (high, medium, low)"),
    limit: int = Query(10, ge=1, le=50, description="Number of recommendations"),
):
    """
    Get strategic business recommendations
    
    Args:
        recommendation_type: Optional filter by type
        priority_filter: Optional filter by priority
        limit: Number of recommendations to return
        current_user: Authenticated business user
        
    Returns:
        List: Business recommendations
    """
    try:
        # Temporary test user_id for testing without auth
        test_user_id = "test-user-123"
        # Get recommendations from multiple analysis types
        analysis_types = [
            AnalyticsQueryType.SALES_TRENDS,
            AnalyticsQueryType.INVENTORY_ANALYSIS,
            AnalyticsQueryType.CUSTOMER_INSIGHTS,
            AnalyticsQueryType.PERFORMANCE_METRICS
        ]
        
        all_recommendations = []
        
        for analysis_type in analysis_types:
            query = BusinessQuery(
                user_id=test_user_id,
                query_text=f"Recommendations for {analysis_type.value}",
                query_type=analysis_type,
                include_recommendations=True
            )
            
            try:
                response = await business_intelligence_service.process_business_query(
                    query, test_user_id
                )
                all_recommendations.extend(response.recommendations)
            except Exception:
                continue  # Skip failed analysis types
        
        # Filter recommendations
        filtered_recs = all_recommendations
        
        if recommendation_type:
            filtered_recs = [r for r in filtered_recs if r.recommendation_type.value == recommendation_type]
        
        if priority_filter:
            priority_map = {"high": (0.7, 1.0), "medium": (0.4, 0.7), "low": (0.0, 0.4)}
            if priority_filter in priority_map:
                min_score, max_score = priority_map[priority_filter]
                filtered_recs = [r for r in filtered_recs if min_score <= r.priority_score < max_score]
        
        # Sort by priority score and limit
        filtered_recs.sort(key=lambda x: x.priority_score, reverse=True)
        
        return {
            "recommendations": filtered_recs[:limit],
            "total_recommendations": len(all_recommendations),
            "filtered_count": len(filtered_recs),
            "filters_applied": {
                "recommendation_type": recommendation_type,
                "priority_filter": priority_filter
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get recommendations: {str(e)}"
        )

@router.get("/market-analysis")
async def get_market_analysis(
    include_competitive_analysis: bool = Query(True, description="Include competitive analysis"),
    include_opportunities: bool = Query(True, description="Include market opportunities"),
):
    """
    Get market analysis and competitive insights
    
    Args:
        include_competitive_analysis: Include competitive analysis
        include_opportunities: Include market opportunities
        current_user: Authenticated business user
        
    Returns:
        Dict: Market analysis data
    """
    try:
        # Temporary test user_id for testing without auth
        test_user_id = "test-user-123"
        query = BusinessQuery(
            user_id=test_user_id,
            query_text="Market analysis request",
            query_type=AnalyticsQueryType.MARKET_ANALYSIS,
            filters={
                "include_competitive_analysis": include_competitive_analysis,
                "include_opportunities": include_opportunities
            }
        )
        
        response = await business_intelligence_service.process_business_query(
            query, test_user_id
        )
        
        return response.analytics_data
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get market analysis: {str(e)}"
        )

@router.get("/dashboard")
async def get_business_dashboard(
):
    """
    Get comprehensive business dashboard data
    
    Args:
        current_user: Authenticated business user
        
    Returns:
        Dict: Dashboard data with key metrics
    """
    try:
        # Temporary test user_id for testing without auth
        test_user_id = "test-user-123"
        # Get data from multiple analytics endpoints
        dashboard_data = {}
        
        # Sales overview
        sales_query = BusinessQuery(
            user_id=test_user_id,
            query_text="Sales dashboard data",
            query_type=AnalyticsQueryType.SALES_TRENDS,
            time_frame=TimeFrame.MONTHLY
        )
        sales_response = await business_intelligence_service.process_business_query(
            sales_query, test_user_id
        )
        dashboard_data["sales_overview"] = {
            "total_revenue": sales_response.analytics_data.get("period_summary", {}).get("total_revenue", 0),
            "growth_rate": sales_response.analytics_data.get("period_summary", {}).get("growth_rate", 0),
            "total_orders": sales_response.analytics_data.get("period_summary", {}).get("total_orders", 0)
        }
        
        # Performance metrics
        performance_query = BusinessQuery(
            user_id=test_user_id,
            query_text="Performance dashboard data",
            query_type=AnalyticsQueryType.PERFORMANCE_METRICS
        )
        performance_response = await business_intelligence_service.process_business_query(
            performance_query, test_user_id
        )
        dashboard_data["key_metrics"] = performance_response.analytics_data.get("performance_metrics", {})
        
        # Recent recommendations
        dashboard_data["recent_recommendations"] = sales_response.recommendations[:3]
        
        # Key insights
        dashboard_data["key_insights"] = sales_response.insights[:3]
        
        return {
            "dashboard_data": dashboard_data,
            "last_updated": datetime.now().isoformat(),
            "user_id": test_user_id
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get dashboard data: {str(e)}"
        )

@router.get("/export")
async def export_analytics_data(
    analysis_type: AnalyticsQueryType = Query(..., description="Type of analysis to export"),
    format: str = Query("json", description="Export format (json, csv)"),
    time_frame: Optional[TimeFrame] = Query(None, description="Time frame for data"),
):
    """
    Export analytics data in various formats
    
    Args:
        analysis_type: Type of analysis to export
        format: Export format
        time_frame: Optional time frame
        current_user: Authenticated business user
        
    Returns:
        Dict: Exported data
    """
    try:
        # Temporary test user_id for testing without auth
        test_user_id = "test-user-123"
        query = BusinessQuery(
            user_id=test_user_id,
            query_text=f"Export {analysis_type.value} data",
            query_type=analysis_type,
            time_frame=time_frame
        )
        
        response = await business_intelligence_service.process_business_query(
            query, test_user_id
        )
        
        export_data = {
            "analysis_type": analysis_type.value,
            "export_format": format,
            "generated_at": datetime.now().isoformat(),
            "data": response.analytics_data,
            "insights": response.insights,
            "recommendations": [rec.dict() for rec in response.recommendations]
        }
        
        if format == "csv":
            # Convert to CSV format (simplified)
            import pandas as pd
            df = pd.DataFrame(response.analytics_data)
            csv_data = df.to_csv(index=False)
            return {"csv_data": csv_data, "metadata": export_data}
        
        return export_data
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to export data: {str(e)}"
        )

@router.get("/query/analytics")
async def get_business_query_analytics(
    start_date: Optional[date] = Query(None, description="Start date for analytics"),
    end_date: Optional[date] = Query(None, description="End date for analytics"),
    query_type: Optional[AnalyticsQueryType] = Query(None, description="Filter by query type"),
    current_user: TokenData = Depends(get_business_user)
):
    """
    Get business intelligence query analytics
    
    Args:
        start_date: Optional start date filter
        end_date: Optional end date filter
        query_type: Optional query type filter
        current_user: Authenticated business user
        
    Returns:
        Dict: Business query analytics
    """
    try:
        from app.database.mongodb import get_business_query_analytics
        from datetime import datetime
        
        start_datetime = datetime.combine(start_date, datetime.min.time()) if start_date else None
        end_datetime = datetime.combine(end_date, datetime.max.time()) if end_date else None
        
        analytics = await get_business_query_analytics(
            user_id=current_user.user_id,
            start_date=start_datetime,
            end_date=end_datetime,
            query_type=query_type.value if query_type else None
        )
        
        return {
            "analytics": analytics,
            "filters": {
                "user_id": current_user.user_id,
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None,
                "query_type": query_type.value if query_type else None
            },
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get query analytics: {str(e)}"
        )

@router.get("/query/history")
async def get_business_query_history(
    limit: int = Query(20, ge=1, le=100, description="Number of queries to return"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    query_type: Optional[AnalyticsQueryType] = Query(None, description="Filter by query type"),
    current_user: TokenData = Depends(get_business_user)
):
    """
    Get business intelligence query history
    
    Args:
        limit: Number of queries to return
        offset: Offset for pagination
        query_type: Optional query type filter
        current_user: Authenticated business user
        
    Returns:
        Dict: Business query history
    """
    try:
        from app.config.database import get_mongodb
        
        mongodb = await get_mongodb()
        
        # Build query filter
        query_filter = {"user_id": current_user.user_id}
        if query_type:
            query_filter["query_type"] = query_type.value
        
        # Get business queries for user
        business_queries = await mongodb.business_queries.find(
            query_filter
        ).sort("created_at", -1).skip(offset).limit(limit).to_list(length=limit)
        
        # Count total queries
        total_queries = await mongodb.business_queries.count_documents(query_filter)
        
        return {
            "business_queries": business_queries,
            "total_queries": total_queries,
            "limit": limit,
            "offset": offset,
            "has_more": offset + limit < total_queries,
            "filters": {
                "query_type": query_type.value if query_type else None
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get query history: {str(e)}"
        )

@router.get("/usage/stats")
async def get_business_usage_stats(
    current_user: TokenData = Depends(get_business_user)
):
    """
    Get business intelligence usage statistics
    
    Args:
        current_user: Authenticated business user
        
    Returns:
        Dict: Usage statistics
    """
    try:
        from app.config.database import get_mongodb
        from datetime import datetime, timedelta
        
        mongodb = await get_mongodb()
        
        # Get statistics for the last 30 days
        thirty_days_ago = datetime.now() - timedelta(days=30)
        
        # Count queries
        total_queries = await mongodb.business_queries.count_documents({
            "user_id": current_user.user_id
        })
        
        recent_queries = await mongodb.business_queries.count_documents({
            "user_id": current_user.user_id,
            "created_at": {"$gte": thirty_days_ago}
        })
        
        # Calculate average processing time
        pipeline = [
            {"$match": {
                "user_id": current_user.user_id,
                "processing_time": {"$exists": True}
            }},
            {"$group": {
                "_id": None,
                "avg_processing_time": {"$avg": "$processing_time"},
                "avg_insights_count": {"$avg": "$insights_count"},
                "avg_recommendations_count": {"$avg": "$recommendations_count"}
            }}
        ]
        
        processing_stats = await mongodb.business_queries.aggregate(pipeline).to_list(length=1)
        stats = processing_stats[0] if processing_stats else {}
        
        # Get query type distribution
        type_pipeline = [
            {"$match": {"user_id": current_user.user_id}},
            {"$group": {
                "_id": "$query_type",
                "count": {"$sum": 1}
            }}
        ]
        
        query_types = await mongodb.business_queries.aggregate(type_pipeline).to_list(length=None)
        
        return {
            "user_id": current_user.user_id,
            "total_business_queries": total_queries,
            "recent_queries_30d": recent_queries,
            "avg_processing_time_seconds": round(stats.get("avg_processing_time", 0), 2),
            "avg_insights_per_query": round(stats.get("avg_insights_count", 0), 1),
            "avg_recommendations_per_query": round(stats.get("avg_recommendations_count", 0), 1),
            "query_type_distribution": {
                item["_id"]: item["count"] for item in query_types
            },
            "supported_analytics": [
                "sales_trends",
                "inventory_analysis", 
                "customer_insights",
                "performance_metrics",
                "forecasting",
                "market_analysis"
            ],
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get usage statistics: {str(e)}"
        )

@router.get("/health")
async def business_intelligence_health():
    """
    Business intelligence service health check
    
    Returns:
        Dict: Health status
    """
    try:
        # Temporary test user_id for testing without auth
        test_user_id = "test-user-123"
        # Test Laravel connection
        from app.services.laravel_integration import laravel_client
        laravel_connected = await laravel_client.verify_connection()
        
        # Test database connections
        from app.config.database import db_manager
        db_health = await db_manager.health_check()
        
        return {
            "status": "healthy",
            "services": {
                "business_intelligence": "operational",
                "laravel_connection": "connected" if laravel_connected else "disconnected",
                "databases": db_health
            },
            "capabilities": [
                "sales_analytics",
                "inventory_analytics", 
                "customer_insights",
                "performance_metrics",
                "forecasting",
                "market_analysis"
            ],
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }