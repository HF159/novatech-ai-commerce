"""
User Data Models

Pydantic models for user profiles, authentication, and user behavior tracking.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, EmailStr, field_validator
from enum import Enum
import uuid

class UserRole(str, Enum):
    """User role enumeration"""
    CUSTOMER = "customer"
    ADMIN = "admin"
    OWNER = "owner"
    SUPPORT = "support"

class EngagementLevel(str, Enum):
    """User engagement level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"

class CustomerSegment(str, Enum):
    """Customer segmentation types"""
    NEW_CUSTOMER = "new_customer"
    OCCASIONAL_BUYER = "occasional_buyer"
    REGULAR_CUSTOMER = "regular_customer"
    VIP_CUSTOMER = "vip_customer"
    AT_RISK = "at_risk"
    CHURNED = "churned"

class PriceSensitivity(str, Enum):
    """Price sensitivity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class UserProfile(BaseModel):
    """
    Complete user profile model for AI personalization
    """
    universal_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    laravel_user_id: Optional[int] = None
    
    # Basic Information
    name: Optional[str] = None
    phone: Optional[str] = None
    role: UserRole = UserRole.CUSTOMER
    
    # AI Profile Data
    ai_profile: Dict[str, Any] = Field(default_factory=dict)
    personality_traits: List[str] = Field(default_factory=list)
    preferences: Dict[str, Any] = Field(default_factory=dict)
    purchase_patterns: Dict[str, Any] = Field(default_factory=dict)
    
    # Behavior Analytics
    engagement_level: EngagementLevel = EngagementLevel.MEDIUM
    customer_segment: CustomerSegment = CustomerSegment.NEW_CUSTOMER
    price_sensitivity: PriceSensitivity = PriceSensitivity.MEDIUM
    
    # Interaction History
    total_conversations: int = 0
    total_purchases: int = 0
    total_spent: float = 0.0
    last_purchase_date: Optional[datetime] = None
    
    # Preferences and Interests
    preferred_categories: List[str] = Field(default_factory=list)
    preferred_brands: List[str] = Field(default_factory=list)
    preferred_price_range: Dict[str, float] = Field(default_factory=dict)
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    last_seen: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "universal_id": "123e4567-e89b-12d3-a456-426614174000",
                "email": "customer@example.com",
                "laravel_user_id": 123,
                "name": "John Doe",
                "role": "customer",
                "ai_profile": {
                    "communication_style": "casual",
                    "response_preference": "detailed",
                    "shopping_goals": ["find deals", "discover new products"]
                },
                "engagement_level": "high",
                "customer_segment": "regular_customer",
                "preferred_categories": ["electronics", "books"],
                "total_purchases": 15,
                "total_spent": 1250.50
            }
        }

class UserProfileUpdate(BaseModel):
    """Model for updating user profile"""
    name: Optional[str] = None
    phone: Optional[str] = None
    ai_profile: Optional[Dict[str, Any]] = None
    personality_traits: Optional[List[str]] = None
    preferences: Optional[Dict[str, Any]] = None
    preferred_categories: Optional[List[str]] = None
    preferred_brands: Optional[List[str]] = None
    preferred_price_range: Optional[Dict[str, float]] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "John Doe",
                "preferences": {
                    "communication_style": "formal",
                    "newsletter": True
                },
                "preferred_categories": ["electronics", "home"]
            }
        }

class UserBehaviorEvent(BaseModel):
    """
    User behavior event for tracking and analysis
    """
    user_id: str
    event_type: str = Field(..., description="Type of event (page_view, product_click, etc.)")
    event_data: Dict[str, Any] = Field(default_factory=dict)
    session_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    
    # Event context
    page_url: Optional[str] = None
    referrer: Optional[str] = None
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    
    # Additional metadata
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "123e4567-e89b-12d3-a456-426614174000",
                "event_type": "product_click",
                "event_data": {
                    "product_id": "prod_123",
                    "product_name": "Wireless Headphones",
                    "category": "electronics",
                    "price": 99.99
                },
                "session_id": "sess_abc123",
                "page_url": "/products/wireless-headphones",
                "timestamp": "2023-01-01T12:00:00Z"
            }
        }

class UserInterest(BaseModel):
    """
    User interest for Neo4j graph storage
    """
    category: str
    subcategory: Optional[str] = None
    intensity_score: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    @field_validator('intensity_score', 'confidence')
    @classmethod
    def validate_scores(cls, v):
        return round(v, 3)

class UserSessionContext(BaseModel):
    """
    User session context for WebSocket connections
    """
    user_id: str
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    
    # Current session state
    current_interests: List[str] = Field(default_factory=list)
    cart_items: List[Dict[str, Any]] = Field(default_factory=list)
    purchase_intent: str = "browsing"  # browsing, considering, buying
    
    # Conversation context
    conversation_id: Optional[str] = None
    message_count: int = 0
    last_message_at: datetime = Field(default_factory=datetime.now)
    
    # Session metadata
    started_at: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)
    is_active: bool = True
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "123e4567-e89b-12d3-a456-426614174000",
                "session_id": "sess_abc123",
                "current_interests": ["electronics", "headphones"],
                "purchase_intent": "considering",
                "message_count": 5,
                "is_active": True
            }
        }

class UserPreferences(BaseModel):
    """
    Detailed user preferences for personalization
    """
    communication_style: str = "friendly"  # formal, casual, friendly
    response_length: str = "medium"  # short, medium, detailed
    language: str = "en"
    timezone: str = "UTC"
    
    # Shopping preferences
    show_prices: bool = True
    currency: str = "USD"
    preferred_payment_methods: List[str] = Field(default_factory=list)
    
    # Notification preferences
    email_notifications: bool = True
    push_notifications: bool = True
    marketing_emails: bool = False
    
    # AI assistant preferences
    ai_personality: str = "helpful"  # helpful, professional, casual
    suggestion_frequency: str = "medium"  # low, medium, high
    
    class Config:
        json_schema_extra = {
            "example": {
                "communication_style": "friendly",
                "response_length": "medium",
                "language": "en",
                "show_prices": True,
                "currency": "USD",
                "email_notifications": True,
                "ai_personality": "helpful"
            }
        }

class UserStats(BaseModel):
    """
    User statistics for analytics and insights
    """
    user_id: str
    
    # Interaction statistics
    total_sessions: int = 0
    total_messages: int = 0
    avg_session_duration: float = 0.0
    
    # Shopping statistics
    total_orders: int = 0
    total_spent: float = 0.0
    avg_order_value: float = 0.0
    
    # Engagement metrics
    last_login: Optional[datetime] = None
    days_since_last_purchase: Optional[int] = None
    engagement_score: float = 0.0
    
    # AI interaction metrics
    ai_recommendations_received: int = 0
    ai_recommendations_clicked: int = 0
    ai_recommendation_conversion_rate: float = 0.0
    
    # Calculated at runtime
    calculated_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "123e4567-e89b-12d3-a456-426614174000",
                "total_sessions": 25,
                "total_messages": 150,
                "total_orders": 8,
                "total_spent": 950.50,
                "engagement_score": 0.85,
                "ai_recommendation_conversion_rate": 0.35
            }
        }