"""
Recommendations API Endpoints

Product recommendation endpoints using AI and user behavior analysis.
"""

from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from app.core.auth import get_current_user, TokenData
from app.services.recommendation_engine import recommendation_engine
from app.models.user import UserProfile
from app.database.mongodb import get_user_profile

router = APIRouter()

class RecommendationRequest(BaseModel):
    """Recommendation request model"""
    recommendation_type: str = "personalized"
    based_on_product: Optional[str] = None
    limit: int = 5
    context: Optional[Dict[str, Any]] = None

class RecommendationResponse(BaseModel):
    """Recommendation response model"""
    recommendations: List[Dict[str, Any]]
    recommendation_type: str
    user_id: str
    total_recommendations: int
    processing_time: float
    algorithms_used: List[str]
    generated_at: str

class RecommendationFeedback(BaseModel):
    """Recommendation feedback model"""
    recommendation_id: str
    interaction_type: str  # viewed, clicked, added_to_cart, purchased, ignored
    product_id: str

@router.post("/", response_model=RecommendationResponse)
async def get_recommendations(
    request: RecommendationRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get personalized product recommendations
    
    Args:
        request: Recommendation request parameters
        current_user: Authenticated user
        
    Returns:
        RecommendationResponse: Personalized recommendations
    """
    try:
        # Validate recommendation type
        valid_types = ["personalized", "similar", "complementary", "trending"]
        if request.recommendation_type not in valid_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid recommendation type. Must be one of: {valid_types}"
            )
        
        # Validate limit
        if request.limit < 1 or request.limit > 20:
            raise HTTPException(
                status_code=400,
                detail="Limit must be between 1 and 20"
            )
        
        # Get recommendations from engine
        result = await recommendation_engine.get_recommendations(
            user_id=current_user.user_id,
            recommendation_type=request.recommendation_type,
            based_on_product=request.based_on_product,
            limit=request.limit,
            context=request.context
        )
        
        return RecommendationResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get recommendations: {str(e)}"
        )

@router.get("/personalized")
async def get_personalized_recommendations(
    limit: int = Query(5, ge=1, le=20, description="Number of recommendations"),
    include_context: bool = Query(True, description="Include user context in recommendations"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get personalized recommendations for user
    
    Args:
        limit: Number of recommendations to return
        include_context: Whether to include user context
        current_user: Authenticated user
        
    Returns:
        Dict: Personalized recommendations
    """
    try:
        context = {}
        if include_context:
            # Get user profile for context
            user_profile = await get_user_profile(current_user.user_id)
            if user_profile:
                context = {
                    "preferred_categories": user_profile.preferred_categories,
                    "price_sensitivity": user_profile.price_sensitivity.value,
                    "customer_segment": user_profile.customer_segment.value
                }
        
        result = await recommendation_engine.get_recommendations(
            user_id=current_user.user_id,
            recommendation_type="personalized",
            limit=limit,
            context=context
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get personalized recommendations: {str(e)}"
        )

@router.get("/similar/{product_id}")
async def get_similar_products(
    product_id: str,
    limit: int = Query(5, ge=1, le=15, description="Number of similar products"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get products similar to a specific product
    
    Args:
        product_id: Product to find similar items for
        limit: Number of similar products to return
        current_user: Authenticated user
        
    Returns:
        Dict: Similar product recommendations
    """
    try:
        result = await recommendation_engine.get_recommendations(
            user_id=current_user.user_id,
            recommendation_type="similar",
            based_on_product=product_id,
            limit=limit
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get similar products: {str(e)}"
        )

@router.get("/complementary/{product_id}")
async def get_complementary_products(
    product_id: str,
    limit: int = Query(5, ge=1, le=10, description="Number of complementary products"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get products that complement a specific product
    
    Args:
        product_id: Product to find complementary items for
        limit: Number of complementary products to return
        current_user: Authenticated user
        
    Returns:
        Dict: Complementary product recommendations
    """
    try:
        result = await recommendation_engine.get_recommendations(
            user_id=current_user.user_id,
            recommendation_type="complementary",
            based_on_product=product_id,
            limit=limit
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get complementary products: {str(e)}"
        )

@router.get("/trending")
async def get_trending_products(
    limit: int = Query(10, ge=1, le=20, description="Number of trending products"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get trending products
    
    Args:
        limit: Number of trending products to return
        current_user: Authenticated user
        
    Returns:
        Dict: Trending product recommendations
    """
    try:
        result = await recommendation_engine.get_recommendations(
            user_id=current_user.user_id,
            recommendation_type="trending",
            limit=limit
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get trending products: {str(e)}"
        )

@router.post("/feedback")
async def submit_recommendation_feedback(
    feedback: RecommendationFeedback,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Submit feedback on recommendation interaction
    
    Args:
        feedback: Recommendation feedback data
        current_user: Authenticated user
        
    Returns:
        Dict: Feedback submission confirmation
    """
    try:
        # Validate interaction type
        valid_interactions = ["viewed", "clicked", "added_to_cart", "purchased", "ignored"]
        if feedback.interaction_type not in valid_interactions:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid interaction type. Must be one of: {valid_interactions}"
            )
        
        # Track the interaction
        await recommendation_engine.track_recommendation_interaction(
            user_id=current_user.user_id,
            recommendation_id=feedback.recommendation_id,
            interaction_type=feedback.interaction_type,
            product_id=feedback.product_id
        )
        
        return {
            "success": True,
            "message": "Feedback submitted successfully",
            "recommendation_id": feedback.recommendation_id,
            "interaction_type": feedback.interaction_type
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to submit feedback: {str(e)}"
        )

@router.get("/history")
async def get_recommendation_history(
    limit: int = Query(50, ge=1, le=200, description="Number of recommendations to retrieve"),
    interaction_type: Optional[str] = Query(None, description="Filter by interaction type"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get user's recommendation history
    
    Args:
        limit: Number of recommendations to retrieve
        interaction_type: Optional filter by interaction type
        current_user: Authenticated user
        
    Returns:
        Dict: User's recommendation history
    """
    try:
        from app.config.database import get_mongodb
        
        mongodb = await get_mongodb()
        
        # Build query
        query = {"user_id": current_user.user_id}
        if interaction_type:
            query["interaction_type"] = interaction_type
        
        # Get recommendation interactions
        interactions = await mongodb.recommendation_interactions.find(query)\
            .sort("timestamp", -1)\
            .limit(limit)\
            .to_list(length=limit)
        
        return {
            "user_id": current_user.user_id,
            "total_interactions": len(interactions),
            "interactions": interactions,
            "filter": {
                "interaction_type": interaction_type,
                "limit": limit
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get recommendation history: {str(e)}"
        )

@router.get("/stats")
async def get_recommendation_stats(
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get user's recommendation statistics
    
    Args:
        current_user: Authenticated user
        
    Returns:
        Dict: User's recommendation statistics
    """
    try:
        from app.config.database import get_mongodb
        
        mongodb = await get_mongodb()
        
        # Get recommendation interactions
        pipeline = [
            {"$match": {"user_id": current_user.user_id}},
            {"$group": {
                "_id": "$interaction_type",
                "count": {"$sum": 1}
            }}
        ]
        
        interaction_stats = await mongodb.recommendation_interactions.aggregate(pipeline).to_list(length=None)
        
        # Calculate stats
        stats = {
            "user_id": current_user.user_id,
            "total_recommendations_received": 0,
            "total_interactions": 0,
            "interaction_breakdown": {},
            "conversion_rate": 0.0
        }
        
        total_interactions = 0
        conversions = 0
        
        for stat in interaction_stats:
            interaction_type = stat["_id"]
            count = stat["count"]
            
            stats["interaction_breakdown"][interaction_type] = count
            total_interactions += count
            
            if interaction_type in ["purchased", "added_to_cart"]:
                conversions += count
        
        stats["total_interactions"] = total_interactions
        stats["conversion_rate"] = conversions / total_interactions if total_interactions > 0 else 0.0
        
        return stats
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get recommendation stats: {str(e)}"
        )