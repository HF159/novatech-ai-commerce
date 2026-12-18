"""
Business Intelligence Data Models

Pydantic models for business analytics, insights, and voice assistant data.
"""

from datetime import datetime, date
from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, Field, field_validator
from enum import Enum
import uuid

class MetricType(str, Enum):
    """Business metric types"""
    SALES = "sales"
    INVENTORY = "inventory"
    CUSTOMER = "customer"
    PERFORMANCE = "performance"
    FORECAST = "forecast"

class TimeFrame(str, Enum):
    """Time frame options for analytics"""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"

class AnalyticsQueryType(str, Enum):
    """Types of analytics queries"""
    SALES_TRENDS = "sales_trends"
    INVENTORY_ANALYSIS = "inventory_analysis"
    CUSTOMER_INSIGHTS = "customer_insights"
    PERFORMANCE_METRICS = "performance_metrics"
    FORECASTING = "forecasting"
    MARKET_ANALYSIS = "market_analysis"

class RecommendationType(str, Enum):
    """Business recommendation types"""
    PRICING = "pricing"
    INVENTORY = "inventory"
    MARKETING = "marketing"
    CUSTOMER_RETENTION = "customer_retention"
    PRODUCT_STRATEGY = "product_strategy"

class VoiceQuery(BaseModel):
    """
    Voice query model for business intelligence
    """
    query_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    
    # Audio data
    audio_data: Optional[str] = None  # Base64 encoded audio data
    audio_format: str = "wav"
    audio_duration: Optional[float] = None
    
    # Transcription
    transcribed_text: Optional[str] = None
    transcription_confidence: Optional[float] = None
    
    # Query processing
    query_type: Optional[AnalyticsQueryType] = None
    conversation_id: Optional[str] = None  # Conversation ID for continuity
    extracted_parameters: Dict[str, Any] = Field(default_factory=dict)
    
    # Response data
    response_text: Optional[str] = None
    response_audio: Optional[str] = None  # Base64 encoded audio data
    
    # Processing metrics
    processing_time: Optional[float] = None
    tokens_used: Optional[int] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.now)
    processed_at: Optional[datetime] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "query_id": "voice_123",
                "user_id": "owner_456",
                "transcribed_text": "What are today's sales numbers?",
                "query_type": "sales_trends",
                "extracted_parameters": {
                    "time_frame": "today",
                    "metric": "sales"
                },
                "processing_time": 2.5
            }
        }

class SalesAnalytics(BaseModel):
    """
    Sales analytics data model
    """
    period_start: date
    period_end: date
    time_frame: TimeFrame
    
    # Sales metrics
    total_revenue: float
    total_orders: int
    avg_order_value: float
    
    # Comparisons
    previous_period_revenue: Optional[float] = None
    revenue_growth_percent: Optional[float] = None
    previous_period_orders: Optional[int] = None
    order_growth_percent: Optional[float] = None
    
    # Detailed breakdowns
    revenue_by_category: Dict[str, float] = Field(default_factory=dict)
    revenue_by_day: List[Dict[str, Any]] = Field(default_factory=list)
    top_products: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Additional metrics
    refund_rate: float = 0.0
    conversion_rate: Optional[float] = None
    
    # Timestamps
    generated_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "period_start": "2023-01-01",
                "period_end": "2023-01-31",
                "time_frame": "monthly",
                "total_revenue": 15750.50,
                "total_orders": 125,
                "avg_order_value": 126.00,
                "revenue_growth_percent": 12.5,
                "revenue_by_category": {
                    "electronics": 8500.00,
                    "books": 4250.50,
                    "home": 3000.00
                }
            }
        }

class InventoryAnalytics(BaseModel):
    """
    Inventory analytics and optimization data
    """
    total_products: int
    total_value: float
    
    # Stock levels
    in_stock_products: int
    low_stock_products: int
    out_of_stock_products: int
    
    # Performance metrics
    inventory_turnover_rate: float
    days_of_inventory: float
    
    # Product analysis
    slow_moving_products: List[Dict[str, Any]] = Field(default_factory=list)
    fast_moving_products: List[Dict[str, Any]] = Field(default_factory=list)
    reorder_recommendations: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Category breakdown
    inventory_by_category: Dict[str, Dict[str, Any]] = Field(default_factory=dict)
    
    # Timestamps
    snapshot_date: date = Field(default_factory=date.today)
    generated_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "total_products": 250,
                "total_value": 45000.00,
                "in_stock_products": 220,
                "low_stock_products": 15,
                "out_of_stock_products": 15,
                "inventory_turnover_rate": 4.2,
                "days_of_inventory": 87,
                "slow_moving_products": [
                    {
                        "product_id": "prod_123",
                        "name": "Old Model Phone",
                        "days_in_stock": 180,
                        "quantity": 25
                    }
                ]
            }
        }

class CustomerInsights(BaseModel):
    """
    Customer analytics and insights
    """
    total_customers: int
    new_customers_period: int
    returning_customers_period: int
    
    # Customer segmentation
    customer_segments: Dict[str, int] = Field(default_factory=dict)
    
    # Engagement metrics
    avg_session_duration: float
    avg_pages_per_session: float
    bounce_rate: float
    
    # Purchase behavior
    avg_customer_lifetime_value: float
    repeat_purchase_rate: float
    avg_time_between_purchases: float
    
    # Geographic distribution
    customers_by_region: Dict[str, int] = Field(default_factory=dict)
    
    # Top customers
    top_customers_by_value: List[Dict[str, Any]] = Field(default_factory=list)
    at_risk_customers: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Timestamps
    period_start: date
    period_end: date
    generated_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "total_customers": 1250,
                "new_customers_period": 85,
                "returning_customers_period": 165,
                "customer_segments": {
                    "vip": 25,
                    "regular": 450,
                    "occasional": 775
                },
                "avg_customer_lifetime_value": 485.50,
                "repeat_purchase_rate": 0.68
            }
        }

class BusinessForecast(BaseModel):
    """
    Business forecasting data
    """
    forecast_type: str  # sales, inventory, customer
    forecast_horizon_days: int
    confidence_level: float = Field(ge=0.0, le=1.0)
    
    # Forecast data
    forecast_data: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Model information
    ml_model_used: str
    accuracy_score: Optional[float] = None
    
    # Recommendations based on forecast
    recommendations: List[str] = Field(default_factory=list)
    
    # Timestamps
    forecast_generated_at: datetime = Field(default_factory=datetime.now)
    valid_until: datetime
    
    class Config:
        json_schema_extra = {
            "example": {
                "forecast_type": "sales",
                "forecast_horizon_days": 30,
                "confidence_level": 0.85,
                "forecast_data": [
                    {
                        "date": "2023-02-01",
                        "predicted_revenue": 1250.00,
                        "confidence_interval": [1100.00, 1400.00]
                    }
                ],
                "ml_model_used": "ARIMA",
                "recommendations": [
                    "Increase inventory for electronics category",
                    "Plan marketing campaign for mid-February"
                ]
            }
        }

class BusinessRecommendation(BaseModel):
    """
    Strategic business recommendation
    """
    recommendation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    recommendation_type: RecommendationType
    
    # Recommendation details
    title: str
    description: str
    reasoning: str
    
    # Impact analysis
    potential_revenue_impact: Optional[float] = None
    implementation_difficulty: str = "medium"  # easy, medium, hard
    estimated_implementation_time: str = "1-2 weeks"
    
    # Priority and urgency
    priority_score: float = Field(ge=0.0, le=1.0)
    urgency: str = "medium"  # low, medium, high
    
    # Action items
    action_items: List[str] = Field(default_factory=list)
    required_resources: List[str] = Field(default_factory=list)
    
    # Status tracking
    status: str = "pending"  # pending, in_progress, completed, rejected
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "recommendation_id": "rec_123",
                "recommendation_type": "pricing",
                "title": "Increase prices on high-demand electronics",
                "description": "Analysis shows 15% price increase opportunity on electronics",
                "reasoning": "High demand, low price sensitivity detected",
                "potential_revenue_impact": 2500.00,
                "priority_score": 0.8,
                "action_items": [
                    "Review competitor pricing",
                    "Update product prices",
                    "Monitor customer response"
                ]
            }
        }

class PerformanceMetrics(BaseModel):
    """
    Overall business performance metrics
    """
    period_start: date
    period_end: date
    
    # Financial KPIs
    revenue: float
    profit_margin: float
    cost_of_goods_sold: float
    
    # Operational KPIs
    order_fulfillment_rate: float
    average_shipping_time: float
    return_rate: float
    
    # Customer KPIs
    customer_acquisition_cost: float
    customer_lifetime_value: float
    net_promoter_score: Optional[float] = None
    
    # Website/App KPIs
    conversion_rate: float
    average_session_duration: float
    page_views: int
    unique_visitors: int
    
    # AI assistant KPIs
    ai_interaction_rate: float
    ai_conversion_rate: float
    ai_satisfaction_score: Optional[float] = None
    
    # Comparison with previous period
    previous_period_comparison: Dict[str, float] = Field(default_factory=dict)
    
    # Timestamps
    generated_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "period_start": "2023-01-01",
                "period_end": "2023-01-31",
                "revenue": 25750.50,
                "profit_margin": 0.35,
                "order_fulfillment_rate": 0.98,
                "customer_acquisition_cost": 45.50,
                "conversion_rate": 0.085,
                "ai_interaction_rate": 0.25,
                "ai_conversion_rate": 0.35
            }
        }

class MarketAnalysis(BaseModel):
    """
    Market analysis and competitive insights
    """
    analysis_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    
    # Market overview
    market_size: Optional[float] = None
    market_growth_rate: Optional[float] = None
    market_trends: List[str] = Field(default_factory=list)
    
    # Competitive analysis
    competitor_count: Optional[int] = None
    market_share: Optional[float] = None
    competitive_advantages: List[str] = Field(default_factory=list)
    competitive_threats: List[str] = Field(default_factory=list)
    
    # Product positioning
    product_category_performance: Dict[str, Dict[str, Any]] = Field(default_factory=dict)
    pricing_position: str = "competitive"  # low, competitive, premium
    
    # Opportunities and threats
    opportunities: List[str] = Field(default_factory=list)
    threats: List[str] = Field(default_factory=list)
    
    # Recommendations
    strategic_recommendations: List[str] = Field(default_factory=list)
    
    # Data sources and reliability
    data_sources: List[str] = Field(default_factory=list)
    confidence_score: float = Field(ge=0.0, le=1.0, default=0.7)
    
    # Timestamps
    analysis_date: date = Field(default_factory=date.today)
    generated_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "analysis_id": "market_123",
                "market_growth_rate": 0.08,
                "market_share": 0.15,
                "competitive_advantages": [
                    "Strong AI customer service",
                    "Competitive pricing",
                    "Fast shipping"
                ],
                "opportunities": [
                    "Expand to mobile commerce",
                    "Add subscription services"
                ],
                "strategic_recommendations": [
                    "Invest in mobile app development",
                    "Enhance AI personalization"
                ]
            }
        }

class BusinessQuery(BaseModel):
    """
    Business intelligence query model
    """
    query_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    
    # Query details
    query_text: str
    query_type: AnalyticsQueryType
    parameters: Dict[str, Any] = Field(default_factory=dict)
    
    # Time range
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    time_frame: Optional[TimeFrame] = None
    
    # Filters
    filters: Dict[str, Any] = Field(default_factory=dict)
    
    # Response format preferences
    include_charts: bool = True
    include_recommendations: bool = True
    response_format: str = "detailed"  # summary, detailed, executive
    
    # Processing status
    status: str = "pending"  # pending, processing, completed, failed
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.now)
    processed_at: Optional[datetime] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "query_id": "bq_123",
                "user_id": "owner_456",
                "query_text": "Show me sales trends for the last 30 days",
                "query_type": "sales_trends",
                "parameters": {
                    "days": 30,
                    "include_comparisons": True
                },
                "time_frame": "daily",
                "include_charts": True,
                "response_format": "detailed"
            }
        }

class BusinessInsightResponse(BaseModel):
    """
    Complete business intelligence response
    """
    query_id: str
    
    # Response data
    analytics_data: Dict[str, Any]
    insights: List[str] = Field(default_factory=list)
    recommendations: List[BusinessRecommendation] = Field(default_factory=list)
    
    # Charts and visualizations
    charts: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Summary
    executive_summary: str
    key_findings: List[str] = Field(default_factory=list)
    
    # Processing metadata
    processing_time: float
    data_sources_used: List[str] = Field(default_factory=list)
    confidence_score: float = Field(ge=0.0, le=1.0)
    
    # Timestamps
    generated_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "query_id": "bq_123",
                "analytics_data": {
                    "total_revenue": 15750.50,
                    "growth_rate": 12.5
                },
                "insights": [
                    "Electronics category showing strong growth",
                    "Weekend sales significantly higher than weekdays"
                ],
                "executive_summary": "Sales performance exceeded expectations with 12.5% growth",
                "processing_time": 2.3,
                "confidence_score": 0.92
            }
        }