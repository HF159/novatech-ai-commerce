"""
Cart API Endpoints

Enhanced cart functionality with sync capabilities compatible with Laravel API format.
Supports offline synchronization and comprehensive cart management.
"""

from fastapi import APIRouter, HTTPException, Depends, status
from typing import Dict, List, Any
from pydantic import BaseModel, Field

from app.services.laravel_integration import laravel_client
from app.api.deps import get_current_user
from app.models.user import UserProfile

router = APIRouter()


class CartItem(BaseModel):
    """Cart item model for sync operations"""
    product_id: int = Field(..., description="Product ID")
    quantity: int = Field(..., ge=1, description="Quantity")


class CartSyncRequest(BaseModel):
    """Request model for cart synchronization"""
    items: List[CartItem] = Field(..., description="List of cart items to sync")


class CartUpdateRequest(BaseModel):
    """Request model for cart item updates"""
    quantity: int = Field(..., ge=1, description="New quantity")


class AddToCartRequest(BaseModel):
    """Request model for adding items to cart"""
    product_id: int = Field(..., description="Product ID to add")
    quantity: int = Field(1, ge=1, description="Quantity to add")


@router.get("/cart", response_model=Dict[str, Any])
async def get_cart(
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Get user's cart items with enhanced metadata
    """
    try:
        cart = await laravel_client.get_cart_contents(current_user.laravel_token)
        
        # Add additional metadata
        if cart and cart.get("items"):
            # Add wishlist status for each cart item
            for item in cart["items"]:
                try:
                    wishlist_status = await laravel_client.check_wishlist_product(
                        str(item["product_id"]), current_user.laravel_token
                    )
                    item["in_wishlist"] = wishlist_status.get("in_wishlist", False)
                except Exception:
                    item["in_wishlist"] = False
        
        return cart
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to fetch cart",
                "message": str(e)
            }
        )


@router.post("/cart", response_model=Dict[str, Any])
async def add_to_cart(
    request: AddToCartRequest,
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Add item to cart with enhanced response
    """
    try:
        result = await laravel_client.add_to_cart(
            product_id=request.product_id,
            quantity=request.quantity,
            user_token=current_user.laravel_token
        )
        
        # Track the event in Neo4j for AI recommendations
        try:
            from app.database.neo4j_db import track_add_to_cart_event
            await track_add_to_cart_event(
                user_id=current_user.user_id,
                product_id=str(request.product_id),
                quantity=request.quantity
            )
        except Exception as e:
            # Log error but don't fail the request
            import logging
            logging.getLogger(__name__).warning(f"Failed to track cart event: {str(e)}")
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to add item to cart",
                "message": str(e)
            }
        )


@router.put("/cart/{cart_item_id}", response_model=Dict[str, Any])
async def update_cart_item(
    cart_item_id: int,
    request: CartUpdateRequest,
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Update cart item quantity
    """
    try:
        result = await laravel_client.update_cart_item(
            cart_item_id=cart_item_id,
            quantity=request.quantity,
            user_token=current_user.laravel_token
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to update cart item",
                "message": str(e)
            }
        )


@router.delete("/cart/{cart_item_id}", response_model=Dict[str, Any])
async def remove_cart_item(
    cart_item_id: int,
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Remove item from cart
    """
    try:
        result = await laravel_client.remove_from_cart(
            cart_item_id=cart_item_id,
            user_token=current_user.laravel_token
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to remove cart item",
                "message": str(e)
            }
        )


@router.delete("/cart", response_model=Dict[str, Any])
async def clear_cart(
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Clear entire cart
    """
    try:
        result = await laravel_client.clear_cart(current_user.laravel_token)
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to clear cart",
                "message": str(e)
            }
        )


@router.get("/cart/summary", response_model=Dict[str, Any])
async def get_cart_summary(
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Get cart summary with totals and counts
    """
    try:
        summary = await laravel_client.get_cart_summary(current_user.laravel_token)
        
        return summary
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to fetch cart summary",
                "message": str(e)
            }
        )


@router.post("/cart/validate", response_model=Dict[str, Any])
async def validate_cart(
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Validate cart before checkout
    """
    try:
        validation = await laravel_client.validate_cart(current_user.laravel_token)
        
        return validation
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to validate cart",
                "message": str(e)
            }
        )


@router.post("/cart/sync", response_model=Dict[str, Any])
async def sync_cart(
    request: CartSyncRequest,
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Sync cart items (React-specific for offline support)
    NEW: POST /cart/sync
    """
    try:
        # Convert Pydantic models to dicts for the Laravel client
        items_dict = [
            {
                "product_id": item.product_id,
                "quantity": item.quantity
            }
            for item in request.items
        ]
        
        result = await laravel_client.sync_cart(
            items=items_dict,
            user_token=current_user.laravel_token
        )
        
        # Track sync event for analytics
        try:
            from app.database.neo4j_db import track_chat_interest
            await track_chat_interest(
                user_id=current_user.user_id,
                interest="cart_sync",
                context="offline_sync"
            )
        except Exception as e:
            # Log error but don't fail the request
            import logging
            logging.getLogger(__name__).warning(f"Failed to track sync event: {str(e)}")
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to sync cart",
                "message": str(e)
            }
        )


@router.post("/cart/batch", response_model=Dict[str, Any])
async def batch_add_to_cart(
    request: CartSyncRequest,
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Batch add multiple items to cart
    Enhanced functionality for bulk operations
    """
    try:
        results = []
        errors = []
        
        for item in request.items:
            try:
                result = await laravel_client.add_to_cart(
                    product_id=item.product_id,
                    quantity=item.quantity,
                    user_token=current_user.laravel_token
                )
                results.append({
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "success": True,
                    "result": result
                })
            except Exception as e:
                errors.append({
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "success": False,
                    "error": str(e)
                })
        
        # Get updated cart summary
        cart_summary = await laravel_client.get_cart_summary(current_user.laravel_token)
        
        return {
            "message": "Batch operation completed",
            "results": results,
            "errors": errors,
            "successful_items": len(results),
            "failed_items": len(errors),
            "cart_summary": cart_summary
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to batch add to cart",
                "message": str(e)
            }
        )


@router.get("/cart/recommendations", response_model=Dict[str, Any])
async def get_cart_recommendations(
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Get product recommendations based on cart contents
    Enhanced AI-powered recommendations
    """
    try:
        # Get current cart
        cart = await laravel_client.get_cart_contents(current_user.laravel_token)
        
        if not cart or not cart.get("items"):
            return {
                "message": "No items in cart",
                "recommendations": []
            }
        
        # Get AI recommendations based on cart items
        from app.services.recommendation_engine import recommendation_engine
        recommendations = await recommendation_engine.get_recommendations(
            user_id=current_user.user_id,
            recommendation_type="complementary",
            limit=6
        )
        
        return {
            "message": "Cart-based recommendations",
            "cart_items_count": len(cart["items"]),
            "recommendations": recommendations
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to get cart recommendations",
                "message": str(e)
            }
        )