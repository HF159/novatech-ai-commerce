"""
Neo4j Database Operations

Graph database operations for user interests, product associations,
and recommendation algorithms.
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

from app.config.database import get_neo4j
from app.models.neo4j_models import (
    UserNode, CategoryNode, BrandNode, InterestNode, ProductNode,
    GraphRelationship, UserInterestGraph, PurchasedRelationship,
    AddedToCartRelationship, MentionedInChatRelationship,
    ProductFrequentlyBoughtWithRelationship
)

logger = logging.getLogger(__name__)

async def create_user_node(user_id: str, email: str, **properties) -> bool:
    """Create user node in Neo4j"""
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            query = """
            MERGE (u:User {universal_id: $user_id})
            SET u.email = $email,
                u.created_at = datetime(),
                u.last_active = datetime()
            """
            
            for key, value in properties.items():
                query += f", u.{key} = ${key}"
            
            params = {"user_id": user_id, "email": email, **properties}
            await session.run(query, params)
            
        return True
    except Exception as e:
        logger.error(f"Failed to create user node: {str(e)}")
        return False

async def update_user_interests(user_id: str, categories: List[str]) -> bool:
    """Update user interest relationships"""
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            for category in categories:
                query = """
                MATCH (u:User {universal_id: $user_id})
                MERGE (c:Category {name: $category})
                MERGE (u)-[r:INTERESTED_IN]->(c)
                SET r.strength = COALESCE(r.strength, 0.0) + 0.1,
                    r.updated_at = datetime(),
                    r.interaction_count = COALESCE(r.interaction_count, 0) + 1
                """
                
                await session.run(query, {"user_id": user_id, "category": category})
        
        return True
    except Exception as e:
        logger.error(f"Failed to update user interests: {str(e)}")
        return False

async def get_user_interest_graph(user_id: str) -> Optional[Dict[str, Any]]:
    """Get user's complete interest graph"""
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            query = """
            MATCH (u:User {universal_id: $user_id})-[r:INTERESTED_IN]->(c:Category)
            RETURN c.name as category, r.strength as strength, r.updated_at as updated_at
            ORDER BY r.strength DESC
            """
            
            result = await session.run(query, {"user_id": user_id})
            records = await result.data()
            
            interests = []
            for record in records:
                interests.append({
                    "category": record["category"],
                    "intensity_score": record["strength"],
                    "updated_at": record["updated_at"]
                })
            
            return {"user_id": user_id, "interests": interests}
            
    except Exception as e:
        logger.error(f"Failed to get user interest graph: {str(e)}")
        return None

async def get_similar_users(user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Find users with similar interests"""
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            query = """
            MATCH (u1:User {universal_id: $user_id})-[:INTERESTED_IN]->(c:Category)<-[:INTERESTED_IN]-(u2:User)
            WHERE u1 <> u2
            WITH u2, count(c) as common_interests
            ORDER BY common_interests DESC
            LIMIT $limit
            RETURN u2.universal_id as user_id, common_interests,
                   common_interests * 1.0 / 10 as similarity
            """
            
            result = await session.run(query, {"user_id": user_id, "limit": limit})
            return await result.data()
            
    except Exception as e:
        logger.error(f"Failed to get similar users: {str(e)}")
        return []

async def get_product_associations(
    identifier: str, 
    relationship_type: str = "FREQUENTLY_BOUGHT_WITH",
    limit: int = 10
) -> List[Dict[str, Any]]:
    """Get product associations from graph"""
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            # This is a simplified version - would need actual product nodes
            query = f"""
            MATCH (c1:Category {{name: $identifier}})-[r:{relationship_type}]->(c2:Category)
            RETURN c2.name as category, r.correlation as strength
            ORDER BY r.correlation DESC
            LIMIT $limit
            """
            
            result = await session.run(query, {"identifier": identifier, "limit": limit})
            records = await result.data()
            
            associations = []
            for record in records:
                associations.append({
                    "product_id": record["category"],  # Simplified
                    "correlation": record["strength"]
                })
            
            return associations
            
    except Exception as e:
        logger.error(f"Failed to get product associations: {str(e)}")
        return []

async def get_user_purchase_history(user_id: str) -> List[Dict[str, Any]]:
    """Get user's purchase history from graph"""
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            query = """
            MATCH (u:User {universal_id: $user_id})-[r:BOUGHT_FROM]->(c:Category)
            RETURN c.name as category, r.purchase_count as count, r.total_value as value
            ORDER BY r.purchase_count DESC
            """
            
            result = await session.run(query, {"user_id": user_id})
            records = await result.data()
            
            purchases = []
            for record in records:
                purchases.append({
                    "product_id": record["category"],  # Simplified
                    "category": record["category"],
                    "purchase_count": record["count"],
                    "total_value": record["value"]
                })
            
            return purchases
            
    except Exception as e:
        logger.error(f"Failed to get user purchase history: {str(e)}")
        return []

# ========================================
# Enhanced Neo4j Operations for MVP
# ========================================

async def create_or_update_product_node(product_data: Dict[str, Any]) -> bool:
    """Create or update product node in Neo4j"""
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            query = """
            MERGE (p:Product {product_id: $product_id})
            SET p.name = $name,
                p.slug = $slug,
                p.price = $price,
                p.category_id = $category_id,
                p.brand_name = $brand_name,
                p.updated_at = datetime()
            
            // Create category relationship
            MERGE (c:Category {id: $category_id})
            MERGE (p)-[:BELONGS_TO_CATEGORY]->(c)
            """
            
            await session.run(query, product_data)
            
        logger.info(f"Created/updated product node: {product_data.get('name')}")
        return True
    except Exception as e:
        logger.error(f"Failed to create/update product node: {str(e)}")
        return False

async def track_chat_interest(user_id: str, conversation_id: str, interests: List[Dict[str, Any]]) -> bool:
    """
    Track interests extracted from chat conversations (MOST IMPORTANT)
    
    Args:
        user_id: User identifier
        conversation_id: Chat conversation ID
        interests: List of interests with type (product_id, category, brand) and sentiment
    """
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            for interest in interests:
                interest_type = interest.get("type", "category")  # product_id, category, brand
                interest_value = interest.get("value")  # ID or name
                sentiment = interest.get("sentiment", "neutral")
                strength_boost = 0.2 if sentiment == "positive" else 0.1
                
                if interest_type == "product_id":
                    # Track interest in specific product
                    query = """
                    MATCH (u:User {universal_id: $user_id})
                    MERGE (p:Product {product_id: $product_id})
                    MERGE (u)-[r:MENTIONED_IN_CHAT]->(p)
                    SET r.conversation_id = $conversation_id,
                        r.sentiment = $sentiment,
                        r.mention_count = COALESCE(r.mention_count, 0) + 1,
                        r.last_mentioned = datetime(),
                        r.strength = COALESCE(r.strength, 0.0) + $strength_boost
                    
                    WITH u, p
                    OPTIONAL MATCH (p)-[:BELONGS_TO_CATEGORY]->(c:Category)
                    WITH u, c WHERE c IS NOT NULL
                    MERGE (u)-[r2:INTERESTED_IN]->(c)
                    SET r2.strength = COALESCE(r2.strength, 0.0) + $strength_boost,
                        r2.updated_at = datetime(),
                        r2.interaction_count = COALESCE(r2.interaction_count, 0) + 1
                    """
                    
                    await session.run(query, {
                        "user_id": user_id,
                        "product_id": interest_value,
                        "conversation_id": conversation_id,
                        "sentiment": sentiment,
                        "strength_boost": strength_boost
                    })
                    
                elif interest_type == "category":
                    # Track interest in category
                    query = """
                    MATCH (u:User {universal_id: $user_id})
                    MERGE (c:Category {name: $category})
                    MERGE (u)-[r:INTERESTED_IN]->(c)
                    SET r.strength = COALESCE(r.strength, 0.0) + $strength_boost,
                        r.updated_at = datetime(),
                        r.interaction_count = COALESCE(r.interaction_count, 0) + 1,
                        r.from_chat = true
                    """
                    
                    await session.run(query, {
                        "user_id": user_id,
                        "category": interest_value,
                        "strength_boost": strength_boost
                    })
        
        logger.info(f"Tracked {len(interests)} chat interests for user {user_id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to track chat interests: {str(e)}")
        return False

async def track_add_to_cart_event(user_id: str, product_id: int, quantity: int = 1) -> bool:
    """Track add-to-cart event as interest signal"""
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            query = """
            MATCH (u:User {universal_id: $user_id})
            MERGE (p:Product {product_id: $product_id})
            MERGE (u)-[r:ADDED_TO_CART]->(p)
            SET r.quantity = $quantity,
                r.added_date = datetime(),
                r.strength = COALESCE(r.strength, 0.0) + 0.3,
                p.cart_add_count = COALESCE(p.cart_add_count, 0) + 1
            
            WITH u, p
            OPTIONAL MATCH (p)-[:BELONGS_TO_CATEGORY]->(c:Category)
            WITH u, c WHERE c IS NOT NULL
            MERGE (u)-[r2:INTERESTED_IN]->(c)
            SET r2.strength = COALESCE(r2.strength, 0.0) + 0.2,
                r2.updated_at = datetime(),
                r2.interaction_count = COALESCE(r2.interaction_count, 0) + 1
            """
            
            await session.run(query, {
                "user_id": user_id,
                "product_id": product_id,
                "quantity": quantity
            })
        
        logger.info(f"Tracked add-to-cart: user {user_id}, product {product_id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to track add-to-cart event: {str(e)}")
        return False

async def track_purchase_event(user_id: str, product_id: int, order_id: str, 
                              purchase_price: float, quantity: int = 1) -> bool:
    """Track purchase event as strong interest signal"""
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            query = """
            MATCH (u:User {universal_id: $user_id})
            MERGE (p:Product {product_id: $product_id})
            MERGE (u)-[r:PURCHASED]->(p)
            SET r.purchase_price = $purchase_price,
                r.purchase_date = datetime(),
                r.order_id = $order_id,
                r.quantity = $quantity,
                r.strength = COALESCE(r.strength, 0.0) + 0.5,
                p.purchase_count = COALESCE(p.purchase_count, 0) + 1,
                p.last_purchased = datetime()
            
            WITH u, p
            OPTIONAL MATCH (p)-[:BELONGS_TO_CATEGORY]->(c:Category)
            WITH u, p, c WHERE c IS NOT NULL
            MERGE (u)-[r2:INTERESTED_IN]->(c)
            SET r2.strength = COALESCE(r2.strength, 0.0) + 0.4,
                r2.updated_at = datetime(),
                r2.interaction_count = COALESCE(r2.interaction_count, 0) + 1
            
            WITH u, p
            OPTIONAL MATCH (u)-[cart:ADDED_TO_CART]->(p)
            SET cart.converted_to_purchase = true
            """
            
            await session.run(query, {
                "user_id": user_id,
                "product_id": product_id,
                "order_id": order_id,
                "purchase_price": purchase_price,
                "quantity": quantity
            })
        
        logger.info(f"Tracked purchase: user {user_id}, product {product_id}, order {order_id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to track purchase event: {str(e)}")
        return False

async def get_frequently_bought_together(product_id: int, limit: int = 5) -> List[Dict[str, Any]]:
    """Get products frequently bought together with given product"""
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            query = """
            MATCH (p1:Product {product_id: $product_id})-[r:FREQUENTLY_BOUGHT_WITH]->(p2:Product)
            RETURN p2.product_id as product_id, 
                   p2.name as name,
                   p2.price as price,
                   r.correlation as correlation,
                   r.co_purchase_count as co_purchase_count
            ORDER BY r.correlation DESC, r.co_purchase_count DESC
            LIMIT $limit
            """
            
            result = await session.run(query, {"product_id": product_id, "limit": limit})
            records = await result.data()
            
            return records
            
    except Exception as e:
        logger.error(f"Failed to get frequently bought together for product {product_id}: {str(e)}")
        return []

async def calculate_frequently_bought_together_relationships() -> bool:
    """
    Calculate frequently bought together relationships from purchase data
    This should be run periodically (e.g., daily) to update recommendations
    """
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            # Find products purchased together in same orders
            query = """
            MATCH (u:User)-[p1:PURCHASED]->(product1:Product),
                  (u)-[p2:PURCHASED]->(product2:Product)
            WHERE p1.order_id = p2.order_id 
              AND product1.product_id < product2.product_id
            WITH product1, product2, count(*) as co_purchase_count
            WHERE co_purchase_count >= 3  // Minimum threshold
            
            // Calculate correlation (simplified)
            MATCH (product1)<-[:PURCHASED]-(users1:User)
            MATCH (product2)<-[:PURCHASED]-(users2:User)
            WITH product1, product2, co_purchase_count,
                 count(DISTINCT users1) as total_buyers_p1,
                 count(DISTINCT users2) as total_buyers_p2
            
            WITH product1, product2, co_purchase_count,
                 toFloat(co_purchase_count) / sqrt(total_buyers_p1 * total_buyers_p2) as correlation
            
            MERGE (product1)-[r:FREQUENTLY_BOUGHT_WITH]->(product2)
            SET r.correlation = correlation,
                r.co_purchase_count = co_purchase_count,
                r.updated_at = datetime()
            
            MERGE (product2)-[r2:FREQUENTLY_BOUGHT_WITH]->(product1)
            SET r2.correlation = correlation,
                r2.co_purchase_count = co_purchase_count,
                r2.updated_at = datetime()
            """
            
            await session.run(query)
            
        logger.info("Updated frequently bought together relationships")
        return True
        
    except Exception as e:
        logger.error(f"Failed to calculate frequently bought together: {str(e)}")
        return False

async def get_personalized_product_recommendations(user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Get personalized product recommendations using graph relationships"""
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            # Simplified recommendation query
            query = """
            MATCH (u:User {universal_id: $user_id})
            
            // Method 1: Products in categories user is interested in
            OPTIONAL MATCH (u)-[interest:INTERESTED_IN]->(cat:Category)<-[:BELONGS_TO_CATEGORY]-(rec1:Product)
            WHERE NOT (u)-[:PURCHASED]->(rec1) AND rec1 IS NOT NULL
            
            WITH u, rec1, interest.strength * 0.6 as category_score, "category_interest" as reason1
            
            // Return category-based recommendations
            RETURN rec1.product_id as product_id,
                   rec1.name as name,
                   rec1.price as price,
                   category_score as recommendation_score,
                   reason1 as recommendation_reason
            ORDER BY category_score DESC
            LIMIT $limit
            """
            
            result = await session.run(query, {"user_id": user_id, "limit": limit})
            records = await result.data()
            
            return records
            
    except Exception as e:
        logger.error(f"Failed to get personalized recommendations for user {user_id}: {str(e)}")
        return []

async def apply_interest_decay(decay_factor: float = 0.95) -> bool:
    """
    Apply time-based decay to user interests (run periodically)
    
    Args:
        decay_factor: Factor to multiply interest strength by (0.95 = 5% decay)
    """
    try:
        driver = await get_neo4j()
        
        async with driver.session() as session:
            # Decay interests older than 30 days
            query = """
            MATCH (u:User)-[r:INTERESTED_IN]->(target)
            WHERE r.updated_at < datetime() - duration('P30D')
            SET r.strength = r.strength * $decay_factor,
                r.last_decay = datetime()
            
            // Remove very weak interests (below threshold)
            WITH u, r, target
            WHERE r.strength < 0.1
            DELETE r
            """
            
            result = await session.run(query, {"decay_factor": decay_factor})
            
        logger.info(f"Applied interest decay with factor {decay_factor}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to apply interest decay: {str(e)}")
        return False