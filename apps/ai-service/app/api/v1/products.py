"""
Products API Endpoints

Enhanced product filtering and search capabilities compatible with Laravel API format.
Supports the new endpoints from the updated API documentation.
"""

from fastapi import APIRouter, HTTPException, Query, Depends, status
from typing import Dict, List, Any, Optional
from app.services.laravel_integration import laravel_client
from app.api.deps import get_current_user_optional
from app.models.user import UserProfile

router = APIRouter()


@router.get("/products", response_model=Dict[str, Any])
async def get_products(
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    min_price: Optional[float] = Query(None, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, description="Maximum price filter"),
    search: Optional[str] = Query(None, description="Search term"),
    sort_by: str = Query("name", description="Sort field (name, price, created_at, average_rating)"),
    sort_direction: str = Query("asc", description="Sort direction (asc, desc)"),
    per_page: int = Query(15, ge=1, le=100, description="Items per page"),
    featured: Optional[bool] = Query(None, description="Filter featured products only"),
    in_stock: Optional[bool] = Query(None, description="Filter in-stock products only"),
    page: int = Query(1, ge=1, description="Page number"),
    current_user: Optional[UserProfile] = Depends(get_current_user_optional)
):
    """
    Get products with filtering and sorting
    Enhanced version supporting all new filter parameters
    """
    try:
        # Build filter parameters
        filters = {}
        if category_id:
            filters["category_id"] = category_id
        if min_price is not None:
            filters["min_price"] = min_price
        if max_price is not None:
            filters["max_price"] = max_price
        if search:
            filters["search"] = search
        if featured is not None:
            filters["featured"] = featured
        if in_stock is not None:
            filters["in_stock"] = in_stock
        
        # Get products from Laravel
        products = await laravel_client.get_products(
            limit=per_page,
            category_id=category_id,
            min_price=min_price,
            max_price=max_price,
            search=search,
            sort_by=sort_by,
            sort_direction=sort_direction,
            featured=featured,
            in_stock=in_stock
        )
        
        # Add user-specific data if authenticated
        if current_user:
            # Add wishlist status for each product
            for product in products.get("data", []):
                try:
                    wishlist_status = await laravel_client.check_wishlist_product(
                        str(product["id"]), current_user.laravel_token
                    )
                    product["in_wishlist"] = wishlist_status.get("in_wishlist", False)
                except Exception:
                    product["in_wishlist"] = False
        
        return products
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to fetch products",
                "message": str(e)
            }
        )


@router.get("/products/search", response_model=Dict[str, Any])
async def search_products(
    q: str = Query(..., description="Search query"),
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    min_price: Optional[float] = Query(None, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, description="Maximum price filter"),
    sort_by: str = Query("name", description="Sort field"),
    sort_direction: str = Query("asc", description="Sort direction"),
    per_page: int = Query(15, ge=1, le=100, description="Items per page"),
    featured: Optional[bool] = Query(None, description="Filter featured products"),
    in_stock: Optional[bool] = Query(None, description="Filter in-stock products"),
    current_user: Optional[UserProfile] = Depends(get_current_user_optional)
):
    """
    Search products with advanced filtering
    NEW: GET /products/search
    """
    try:
        # Use the new advanced search method
        results = await laravel_client.search_products_advanced(
            query=q,
            category_id=category_id,
            min_price=min_price,
            max_price=max_price,
            featured=featured,
            in_stock=in_stock,
            sort_by=sort_by,
            sort_direction=sort_direction,
            per_page=per_page
        )
        
        # Add user-specific data if authenticated
        if current_user and results.get("data"):
            for product in results["data"]:
                try:
                    wishlist_status = await laravel_client.check_wishlist_product(
                        str(product["id"]), current_user.laravel_token
                    )
                    product["in_wishlist"] = wishlist_status.get("in_wishlist", False)
                except Exception:
                    product["in_wishlist"] = False
        
        return results
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to search products",
                "message": str(e)
            }
        )


@router.get("/products/filters", response_model=Dict[str, Any])
async def get_product_filters():
    """
    Get available filter options for products
    NEW: GET /products/filters
    """
    try:
        filters = await laravel_client.get_product_filters()
        return {
            "data": filters
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to fetch product filters",
                "message": str(e)
            }
        )


@router.get("/products/featured", response_model=Dict[str, Any])
async def get_featured_products(
    limit: int = Query(10, ge=1, le=50, description="Number of products to return"),
    current_user: Optional[UserProfile] = Depends(get_current_user_optional)
):
    """
    Get featured products
    Enhanced with user-specific data
    """
    try:
        products = await laravel_client.get_featured_products(limit=limit)
        
        # Add user-specific data if authenticated
        if current_user and products.get("data"):
            for product in products["data"]:
                try:
                    wishlist_status = await laravel_client.check_wishlist_product(
                        str(product["id"]), current_user.laravel_token
                    )
                    product["in_wishlist"] = wishlist_status.get("in_wishlist", False)
                except Exception:
                    product["in_wishlist"] = False
        
        return products
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to fetch featured products",
                "message": str(e)
            }
        )


@router.get("/products/{product_id}/related", response_model=Dict[str, Any])
async def get_related_products(
    product_id: int,
    current_user: Optional[UserProfile] = Depends(get_current_user_optional)
):
    """
    Get related products
    Enhanced with user-specific data
    """
    try:
        products = await laravel_client.get_related_products(product_id)
        
        # Add user-specific data if authenticated
        if current_user and products.get("data"):
            for product in products["data"]:
                try:
                    wishlist_status = await laravel_client.check_wishlist_product(
                        str(product["id"]), current_user.laravel_token
                    )
                    product["in_wishlist"] = wishlist_status.get("in_wishlist", False)
                except Exception:
                    product["in_wishlist"] = False
        
        return products
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to fetch related products",
                "message": str(e)
            }
        )


@router.get("/products/{product_slug}", response_model=Dict[str, Any])
async def get_product_details(
    product_slug: str,
    current_user: Optional[UserProfile] = Depends(get_current_user_optional)
):
    """
    Get single product details
    Enhanced with user-specific data
    """
    try:
        product = await laravel_client.get_product_details(product_slug)
        
        # Add user-specific data if authenticated
        if current_user and product.get("data"):
            try:
                wishlist_status = await laravel_client.check_wishlist_product(
                    str(product["data"]["id"]), current_user.laravel_token
                )
                product["data"]["in_wishlist"] = wishlist_status.get("in_wishlist", False)
                
                # Check if user can review this product
                can_review = await laravel_client.can_user_review(
                    str(product["data"]["id"]), current_user.laravel_token
                )
                product["data"]["can_review"] = can_review.get("can_review", False)
                product["data"]["has_reviewed"] = can_review.get("has_reviewed", False)
                
            except Exception:
                product["data"]["in_wishlist"] = False
                product["data"]["can_review"] = False
                product["data"]["has_reviewed"] = False
        
        return product
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to fetch product details",
                "message": str(e)
            }
        )


@router.get("/products/{product_id}/reviews", response_model=Dict[str, Any])
async def get_product_reviews(
    product_id: int,
    rating: Optional[int] = Query(None, ge=1, le=5, description="Filter by rating"),
    sort_by: str = Query("created_at", description="Sort field (rating, created_at, helpful_count)"),
    sort_direction: str = Query("desc", description="Sort direction"),
    per_page: int = Query(10, ge=1, le=50, description="Items per page"),
    page: int = Query(1, ge=1, description="Page number")
):
    """
    Get product reviews
    Enhanced with new sorting and filtering options
    """
    try:
        reviews = await laravel_client.get_product_reviews(
            product_id=str(product_id),
            rating=rating,
            sort_by=sort_by,
            sort_direction=sort_direction,
            per_page=per_page
        )
        
        return reviews
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to fetch product reviews",
                "message": str(e)
            }
        )


@router.get("/products/{product_id}/can-review", response_model=Dict[str, Any])
async def can_review_product(
    product_id: int,
    current_user: UserProfile = Depends(get_current_user_optional)
):
    """
    Check if user can review product
    NEW: GET /products/{productId}/can-review
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    try:
        can_review = await laravel_client.can_user_review(
            str(product_id), current_user.laravel_token
        )
        
        return can_review
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to check review eligibility",
                "message": str(e)
            }
        )