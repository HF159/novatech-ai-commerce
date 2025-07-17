"""
Neo4j Graph Data Models

Models for Neo4j graph database entities and relationships.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, Field, field_validator
from enum import Enum
import uuid

class NodeType(str, Enum):
    """Neo4j node types"""
    USER = "User"
    PRODUCT = "Product"
    CATEGORY = "Category"
    BRAND = "Brand"
    INTEREST = "Interest"
    BEHAVIOR_PATTERN = "BehaviorPattern"
    PRICE_SEGMENT = "PriceSegment"
    PRODUCT_FEATURE = "ProductFeature"
    STORE = "Store"

class RelationshipType(str, Enum):
    """Neo4j relationship types"""
    INTERESTED_IN = "INTERESTED_IN"
    PURCHASED = "PURCHASED"
    ADDED_TO_CART = "ADDED_TO_CART"
    VIEWED = "VIEWED"
    PREFERS_PRICE = "PREFERS_PRICE"
    EXHIBITS = "EXHIBITS"
    BOUGHT_FROM = "BOUGHT_FROM"
    FREQUENTLY_BOUGHT_WITH = "FREQUENTLY_BOUGHT_WITH"
    SIMILAR_TO = "SIMILAR_TO"
    COMPETES_WITH = "COMPETES_WITH"
    SHOPS_AT = "SHOPS_AT"
    STRONG_IN = "STRONG_IN"
    HAS_FEATURE = "HAS_FEATURE"
    VALUES_FEATURE = "VALUES_FEATURE"
    BELONGS_TO_CATEGORY = "BELONGS_TO_CATEGORY"
    MENTIONED_IN_CHAT = "MENTIONED_IN_CHAT"

class UserNode(BaseModel):
    """
    User node in Neo4j graph
    """
    universal_id: str
    email: str
    created_at: datetime = Field(default_factory=datetime.now)
    last_active: datetime = Field(default_factory=datetime.now)
    
    # User properties for graph analysis
    engagement_level: str = "medium"
    customer_segment: str = "regular"
    total_purchases: int = 0
    total_spent: float = 0.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "universal_id": "123e4567-e89b-12d3-a456-426614174000",
                "email": "customer@example.com",
                "engagement_level": "high",
                "customer_segment": "vip",
                "total_purchases": 15,
                "total_spent": 1250.50
            }
        }

class CategoryNode(BaseModel):
    """
    Product category node
    """
    name: str
    parent_id: Optional[str] = None
    level: int = 0
    popularity_score: float = 0.0
    
    # Category analytics
    total_products: int = 0
    avg_price: float = 0.0
    total_sales: float = 0.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Electronics",
                "level": 1,
                "popularity_score": 0.85,
                "total_products": 125,
                "avg_price": 299.99,
                "total_sales": 15750.50
            }
        }

class BrandNode(BaseModel):
    """
    Brand node for brand preferences
    """
    name: str
    reputation_score: float = Field(ge=0.0, le=1.0, default=0.5)
    price_tier: str = "medium"  # low, medium, high, premium
    
    # Brand analytics
    total_products: int = 0
    avg_rating: float = 0.0
    market_share: float = 0.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Apple",
                "reputation_score": 0.92,
                "price_tier": "premium",
                "total_products": 45,
                "avg_rating": 4.7,
                "market_share": 0.25
            }
        }

class ProductNode(BaseModel):
    """
    Product node in Neo4j graph
    """
    product_id: int  # Laravel product ID
    name: str
    slug: str
    price: float
    category_id: int
    brand_name: Optional[str] = None
    
    # Product analytics for graph
    view_count: int = 0
    purchase_count: int = 0
    cart_add_count: int = 0
    avg_rating: float = 0.0
    review_count: int = 0
    
    # Graph-specific properties
    popularity_score: float = 0.0
    conversion_rate: float = 0.0
    last_purchased: Optional[datetime] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": 123,
                "name": "iPhone 15",
                "slug": "iphone-15",
                "price": 999.99,
                "category_id": 1,
                "brand_name": "Apple",
                "view_count": 245,
                "purchase_count": 45,
                "cart_add_count": 89,
                "avg_rating": 4.5,
                "popularity_score": 0.85
            }
        }

class InterestNode(BaseModel):
    """
    User interest node
    """
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    category: str
    subcategory: Optional[str] = None
    intensity_score: float = Field(ge=0.0, le=1.0)
    
    # Interest metadata
    created_from: str = "behavior_analysis"  # behavior_analysis, explicit, inferred
    confidence: float = Field(ge=0.0, le=1.0)
    last_reinforced: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "interest_123",
                "category": "electronics",
                "subcategory": "headphones",
                "intensity_score": 0.85,
                "created_from": "behavior_analysis",
                "confidence": 0.92
            }
        }

class BehaviorPatternNode(BaseModel):
    """
    User behavior pattern node
    """
    pattern_name: str
    description: str
    frequency: str = "medium"  # low, medium, high
    
    # Pattern characteristics
    pattern_type: str = "shopping"  # shopping, browsing, research
    time_based: bool = False
    seasonal: bool = False
    
    class Config:
        json_schema_extra = {
            "example": {
                "pattern_name": "weekend_shopper",
                "description": "Shops primarily on weekends",
                "frequency": "high",
                "pattern_type": "shopping",
                "time_based": True
            }
        }

class PriceSegmentNode(BaseModel):
    """
    Price segment node for price preferences
    """
    range: str  # "0-50", "50-100", "100-200", etc.
    label: str  # "budget", "mid-range", "premium", "luxury"
    percentage_of_products: float = Field(ge=0.0, le=100.0)
    
    # Segment analytics
    avg_conversion_rate: float = 0.0
    customer_count: int = 0
    
    class Config:
        json_schema_extra = {
            "example": {
                "range": "50-100",
                "label": "mid-range",
                "percentage_of_products": 35.5,
                "avg_conversion_rate": 0.12,
                "customer_count": 450
            }
        }

class ProductFeatureNode(BaseModel):
    """
    Product feature node
    """
    feature_name: str
    importance_weight: float = Field(ge=0.0, le=1.0)
    feature_type: str = "functional"  # functional, aesthetic, performance
    
    # Feature analytics
    mention_frequency: int = 0
    correlation_with_purchases: float = 0.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "feature_name": "noise_cancellation",
                "importance_weight": 0.85,
                "feature_type": "functional",
                "mention_frequency": 125,
                "correlation_with_purchases": 0.73
            }
        }

class StoreNode(BaseModel):
    """
    Store node for multi-tenant support
    """
    store_id: str
    name: str
    domain: str
    
    # Store analytics
    total_customers: int = 0
    total_revenue: float = 0.0
    avg_order_value: float = 0.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "store_id": "store_123",
                "name": "TechWorld Electronics",
                "domain": "techworld.com",
                "total_customers": 1250,
                "total_revenue": 85000.50,
                "avg_order_value": 145.75
            }
        }

class GraphRelationship(BaseModel):
    """
    Base class for graph relationships
    """
    relationship_type: RelationshipType
    from_node_id: str
    to_node_id: str
    
    # Relationship metadata
    strength: float = Field(ge=0.0, le=1.0, default=0.5)
    confidence: float = Field(ge=0.0, le=1.0, default=0.5)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    # Relationship properties (varies by type)
    properties: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_schema_extra = {
            "example": {
                "relationship_type": "INTERESTED_IN",
                "from_node_id": "user_123",
                "to_node_id": "category_456",
                "strength": 0.8,
                "confidence": 0.9,
                "properties": {
                    "last_interaction": "2023-01-01T12:00:00Z",
                    "interaction_count": 15
                }
            }
        }

class InterestedInRelationship(GraphRelationship):
    """
    User interested in category relationship
    """
    relationship_type: RelationshipType = RelationshipType.INTERESTED_IN
    
    # Specific properties for interest relationships
    interaction_count: int = 0
    last_interaction: datetime = Field(default_factory=datetime.now)
    interaction_types: List[str] = Field(default_factory=list)
    
    class Config:
        json_schema_extra = {
            "example": {
                "from_node_id": "user_123",
                "to_node_id": "category_electronics",
                "strength": 0.85,
                "interaction_count": 25,
                "interaction_types": ["view", "search", "purchase"]
            }
        }

class FrequentlyBoughtWithRelationship(GraphRelationship):
    """
    Categories frequently bought together
    """
    relationship_type: RelationshipType = RelationshipType.FREQUENTLY_BOUGHT_WITH
    
    # Co-purchase analytics
    correlation: float = Field(ge=0.0, le=1.0)
    co_purchase_count: int = 0
    avg_time_between: Optional[float] = None  # hours
    
    class Config:
        json_schema_extra = {
            "example": {
                "from_node_id": "category_phones",
                "to_node_id": "category_cases",
                "correlation": 0.75,
                "co_purchase_count": 85,
                "avg_time_between": 2.5
            }
        }

class PrefersPriceRelationship(GraphRelationship):
    """
    User price preference relationship
    """
    relationship_type: RelationshipType = RelationshipType.PREFERS_PRICE
    
    # Price preference data
    preference: str = "mid_range"  # budget, mid_range, premium, luxury
    purchase_count_in_range: int = 0
    avg_purchase_amount: float = 0.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "from_node_id": "user_123",
                "to_node_id": "price_segment_mid",
                "preference": "mid_range",
                "purchase_count_in_range": 12,
                "avg_purchase_amount": 125.50
            }
        }

class PurchasedRelationship(GraphRelationship):
    """
    User purchased product relationship
    """
    relationship_type: RelationshipType = RelationshipType.PURCHASED
    
    # Purchase details
    purchase_price: float
    purchase_date: datetime = Field(default_factory=datetime.now)
    order_id: Optional[str] = None
    quantity: int = 1
    
    class Config:
        json_schema_extra = {
            "example": {
                "from_node_id": "user_123",
                "to_node_id": "product_456",
                "purchase_price": 299.99,
                "quantity": 2,
                "order_id": "ORD-2023-001"
            }
        }

class AddedToCartRelationship(GraphRelationship):
    """
    User added product to cart relationship
    """
    relationship_type: RelationshipType = RelationshipType.ADDED_TO_CART
    
    # Cart details
    added_date: datetime = Field(default_factory=datetime.now)
    quantity: int = 1
    converted_to_purchase: bool = False
    days_in_cart: Optional[int] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "from_node_id": "user_123",
                "to_node_id": "product_456",
                "quantity": 1,
                "converted_to_purchase": True,
                "days_in_cart": 2
            }
        }

class MentionedInChatRelationship(GraphRelationship):
    """
    Product/Category mentioned in chat conversation
    """
    relationship_type: RelationshipType = RelationshipType.MENTIONED_IN_CHAT
    
    # Chat context
    conversation_id: str
    mention_type: str = "product"  # product, category, brand
    sentiment: str = "neutral"  # positive, negative, neutral
    mention_count: int = 1
    last_mentioned: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "from_node_id": "user_123",
                "to_node_id": "product_456",
                "conversation_id": "conv_789",
                "mention_type": "product",
                "sentiment": "positive",
                "mention_count": 3
            }
        }

class ProductFrequentlyBoughtWithRelationship(GraphRelationship):
    """
    Products frequently bought together
    """
    relationship_type: RelationshipType = RelationshipType.FREQUENTLY_BOUGHT_WITH
    
    # Co-purchase analytics
    correlation: float = Field(ge=0.0, le=1.0)
    co_purchase_count: int = 0
    total_orders_analyzed: int = 0
    avg_time_between_minutes: Optional[float] = None
    confidence_score: float = Field(ge=0.0, le=1.0, default=0.5)
    
    class Config:
        json_schema_extra = {
            "example": {
                "from_node_id": "product_123",
                "to_node_id": "product_456",
                "correlation": 0.75,
                "co_purchase_count": 85,
                "total_orders_analyzed": 200,
                "avg_time_between_minutes": 150.5
            }
        }

class GraphQuery(BaseModel):
    """
    Graph query model for Neo4j operations
    """
    query_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    query_type: str  # recommendation, analysis, pattern_detection
    
    # Query parameters
    user_id: Optional[str] = None
    node_types: List[NodeType] = Field(default_factory=list)
    relationship_types: List[RelationshipType] = Field(default_factory=list)
    
    # Query filters
    filters: Dict[str, Any] = Field(default_factory=dict)
    limit: int = 10
    
    # Cypher query (if custom)
    cypher_query: Optional[str] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_schema_extra = {
            "example": {
                "query_id": "graph_query_123",
                "query_type": "recommendation",
                "user_id": "user_456",
                "node_types": ["Category"],
                "relationship_types": ["INTERESTED_IN", "FREQUENTLY_BOUGHT_WITH"],
                "limit": 5
            }
        }

class GraphAnalysisResult(BaseModel):
    """
    Result of graph analysis
    """
    query_id: str
    analysis_type: str
    
    # Results
    nodes: List[Dict[str, Any]] = Field(default_factory=list)
    relationships: List[Dict[str, Any]] = Field(default_factory=list)
    insights: List[str] = Field(default_factory=list)
    
    # Metrics
    total_nodes_analyzed: int = 0
    total_relationships_analyzed: int = 0
    execution_time: float = 0.0
    
    # Analysis metadata
    confidence_score: float = Field(ge=0.0, le=1.0)
    data_freshness: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "query_id": "graph_query_123",
                "analysis_type": "user_interests",
                "nodes": [
                    {
                        "id": "category_electronics",
                        "name": "Electronics",
                        "strength": 0.85
                    }
                ],
                "insights": [
                    "User shows strong interest in electronics",
                    "Likely to purchase accessories"
                ],
                "confidence_score": 0.92
            }
        }

class UserInterestGraph(BaseModel):
    """
    Complete user interest graph representation
    """
    user_id: str
    
    # Interest nodes connected to user
    interests: List[InterestNode] = Field(default_factory=list)
    categories: List[CategoryNode] = Field(default_factory=list)
    brands: List[BrandNode] = Field(default_factory=list)
    price_segments: List[PriceSegmentNode] = Field(default_factory=list)
    
    # Relationships
    relationships: List[GraphRelationship] = Field(default_factory=list)
    
    # Graph metrics
    total_connections: int = 0
    avg_relationship_strength: float = 0.0
    graph_density: float = 0.0
    
    # Graph metadata
    last_updated: datetime = Field(default_factory=datetime.now)
    update_frequency: str = "real_time"
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_123",
                "total_connections": 25,
                "avg_relationship_strength": 0.72,
                "graph_density": 0.15,
                "update_frequency": "real_time"
            }
        }

class GraphUpdateOperation(BaseModel):
    """
    Graph update operation for batch processing
    """
    operation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    operation_type: str  # create, update, delete, merge
    
    # Node operations
    nodes_to_create: List[Dict[str, Any]] = Field(default_factory=list)
    nodes_to_update: List[Dict[str, Any]] = Field(default_factory=list)
    nodes_to_delete: List[str] = Field(default_factory=list)
    
    # Relationship operations
    relationships_to_create: List[GraphRelationship] = Field(default_factory=list)
    relationships_to_update: List[GraphRelationship] = Field(default_factory=list)
    relationships_to_delete: List[str] = Field(default_factory=list)
    
    # Operation metadata
    priority: str = "normal"  # low, normal, high
    batch_size: int = 100
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.now)
    scheduled_at: Optional[datetime] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "operation_id": "graph_op_123",
                "operation_type": "update",
                "priority": "high",
                "batch_size": 50
            }
        }