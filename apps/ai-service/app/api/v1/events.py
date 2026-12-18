"""
Event Tracking API Endpoints

Handles webhooks and events from Laravel for tracking user behavior
in the Neo4j interest graph system.
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import Dict, List, Optional
import logging
from datetime import datetime

from app.services.ai_service import ai_service
from app.database.neo4j_db import (
    track_add_to_cart_event, 
    track_purchase_event,
    create_or_update_product_node
)
from app.api.deps import verify_service_token
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/events", tags=["events"])

class AddToCartEvent(BaseModel):
    """Add to cart event from Laravel"""
    user_id: str
    product_id: int
    quantity: int = 1
    product_data: Optional[Dict] = None  # Product info for Neo4j node creation

class PurchaseEvent(BaseModel):
    """Purchase completion event from Laravel"""
    user_id: str
    order_id: str
    items: List[Dict]  # List of purchased items with product_id, quantity, price
    total_amount: float
    
class ProductSyncEvent(BaseModel):
    """Product data sync event from Laravel"""
    products: List[Dict]  # Product data to sync to Neo4j

@router.post("/add-to-cart")
async def handle_add_to_cart(
    event: AddToCartEvent,
    background_tasks: BackgroundTasks,
    token_valid: bool = Depends(verify_service_token)
):
    """
    Handle add-to-cart events from Laravel
    
    This endpoint should be called by Laravel when users add items to cart
    """
    try:
        # Create/update product node in Neo4j if product data provided
        if event.product_data:
            background_tasks.add_task(
                create_or_update_product_node,
                event.product_data
            )
        
        # Track the add-to-cart event
        success = await track_add_to_cart_event(
            event.user_id,
            event.product_id,
            event.quantity
        )
        
        if success:
            logger.info(f"Add-to-cart tracked: user {event.user_id}, product {event.product_id}")
            return {
                "success": True,
                "message": "Add-to-cart event tracked successfully",
                "user_id": event.user_id,
                "product_id": event.product_id
            }
        else:
            logger.warning(f"Failed to track add-to-cart: user {event.user_id}, product {event.product_id}")
            return {
                "success": False,
                "message": "Failed to track add-to-cart event"
            }
            
    except Exception as e:
        logger.error(f"Error handling add-to-cart event: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to handle add-to-cart event: {str(e)}"
        )

@router.post("/purchase-completed")
async def handle_purchase_completion(
    event: PurchaseEvent,
    background_tasks: BackgroundTasks,
    token_valid: bool = Depends(verify_service_token)
):
    """
    Handle purchase completion events from Laravel
    
    This endpoint should be called by Laravel when orders are completed/paid
    """
    try:
        # Track each purchased item
        tracked_items = []
        
        for item in event.items:
            product_id = item.get("product_id")
            quantity = item.get("quantity", 1)
            price = item.get("price", 0.0)
            
            if product_id:
                success = await track_purchase_event(
                    event.user_id,
                    product_id,
                    event.order_id,
                    price,
                    quantity
                )
                
                if success:
                    tracked_items.append(product_id)
                    logger.info(f"Purchase tracked: user {event.user_id}, product {product_id}, order {event.order_id}")
                else:
                    logger.warning(f"Failed to track purchase: user {event.user_id}, product {product_id}")
        
        # Also use the AI service's purchase tracking (for additional processing)
        background_tasks.add_task(
            ai_service.track_purchase_completion,
            event.user_id,
            {
                "id": event.order_id,
                "items": event.items,
                "total": event.total_amount
            }
        )
        
        return {
            "success": True,
            "message": f"Purchase event tracked for {len(tracked_items)} items",
            "user_id": event.user_id,
            "order_id": event.order_id,
            "tracked_items": tracked_items
        }
        
    except Exception as e:
        logger.error(f"Error handling purchase completion: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to handle purchase completion: {str(e)}"
        )

@router.post("/sync-products")
async def sync_product_data(
    event: ProductSyncEvent,
    background_tasks: BackgroundTasks,
    token_valid: bool = Depends(verify_service_token)
):
    """
    Sync product data from Laravel to Neo4j
    
    This endpoint can be called periodically to keep product data in sync
    """
    try:
        # Process products in background
        for product_data in event.products:
            background_tasks.add_task(
                create_or_update_product_node,
                product_data
            )
        
        logger.info(f"Queued {len(event.products)} products for Neo4j sync")
        
        return {
            "success": True,
            "message": f"Queued {len(event.products)} products for sync",
            "products_count": len(event.products)
        }
        
    except Exception as e:
        logger.error(f"Error syncing product data: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to sync product data: {str(e)}"
        )

@router.get("/health")
async def events_health_check():
    """Health check for events service"""
    try:
        # Test Neo4j connection
        from app.config.database import get_neo4j
        driver = await get_neo4j()
        
        # Simple test query
        async with driver.session() as session:
            result = await session.run("RETURN 1 as test")
            await result.single()
        
        return {
            "status": "healthy",
            "service": "events_tracking",
            "neo4j_connection": "ok",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Events health check failed: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail=f"Service unhealthy: {str(e)}"
        )

@router.get("/user/{user_id}/interests")
async def get_user_interests(user_id: str):
    """
    Get user's current interests from the graph
    
    Useful for debugging and analytics
    """
    try:
        from app.database.neo4j_db import get_user_interest_graph
        
        interest_graph = await get_user_interest_graph(user_id)
        
        if interest_graph:
            return {
                "success": True,
                "user_id": user_id,
                "interests": interest_graph.get("interests", []),
                "total_interests": len(interest_graph.get("interests", []))
            }
        else:
            return {
                "success": True,
                "user_id": user_id,
                "interests": [],
                "total_interests": 0,
                "message": "No interests found for user"
            }
            
    except Exception as e:
        logger.error(f"Error getting user interests: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get user interests: {str(e)}"
        )

@router.get("/recommendations/{user_id}")
async def get_user_recommendations(
    user_id: str,
    limit: int = 10
):
    """
    Get personalized recommendations based on interest graph
    """
    try:
        from app.database.neo4j_db import get_personalized_product_recommendations
        
        recommendations = await get_personalized_product_recommendations(user_id, limit)
        
        return {
            "success": True,
            "user_id": user_id,
            "recommendations": recommendations,
            "total_recommendations": len(recommendations)
        }
        
    except Exception as e:
        logger.error(f"Error getting recommendations: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get recommendations: {str(e)}"
        )