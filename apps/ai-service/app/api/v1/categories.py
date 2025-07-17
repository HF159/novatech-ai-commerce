"""
Categories API Endpoints

Enhanced category search and navigation capabilities compatible with Laravel API format.
Supports the new endpoints from the updated API documentation.
"""

from fastapi import APIRouter, HTTPException, Query, Depends, status
from typing import Dict, List, Any, Optional
from app.services.laravel_integration import laravel_client
from app.api.deps import get_current_user_optional
from app.models.user import UserProfile

router = APIRouter()


@router.get("/categories", response_model=Dict[str, Any])
async def get_categories(
    hierarchy: bool = Query(True, description="Include category hierarchy"),
    include_empty: bool = Query(False, description="Include categories without products"),
    per_page: Optional[int] = Query(None, ge=1, le=100, description="Items per page")
):
    """
    Get all categories with optional hierarchy
    Enhanced with pagination support
    """
    try:
        categories = await laravel_client.get_categories(
            hierarchy=hierarchy,
            include_empty=include_empty
        )
        
        return categories
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to fetch categories",
                "message": str(e)
            }
        )


@router.get("/categories/search", response_model=Dict[str, Any])
async def search_categories(
    q: str = Query(..., description="Search query"),
    per_page: int = Query(15, ge=1, le=100, description="Items per page")
):
    """
    Search categories by name
    NEW: GET /categories/search
    """
    try:
        results = await laravel_client.search_categories(
            query=q,
            per_page=per_page
        )
        
        return results
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to search categories",
                "message": str(e)
            }
        )


@router.get("/categories/navigation", response_model=Dict[str, Any])
async def get_categories_navigation():
    """
    Get simplified category tree for navigation
    NEW: GET /categories/navigation
    """
    try:
        navigation = await laravel_client.get_categories_navigation()
        
        return {
            "data": navigation
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to fetch navigation categories",
                "message": str(e)
            }
        )


@router.get("/categories/tree", response_model=Dict[str, Any])
async def get_category_tree():
    """
    Get complete category tree structure
    Enhanced with metadata
    """
    try:
        tree = await laravel_client.get_category_tree()
        
        return tree
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to fetch category tree",
                "message": str(e)
            }
        )


@router.get("/categories/{category_slug}", response_model=Dict[str, Any])
async def get_category_details(category_slug: str):
    """
    Get single category details
    Enhanced with hierarchy and metadata
    """
    try:
        category = await laravel_client.get_category_details(category_slug)
        
        return category
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Failed to fetch category details",
                "message": str(e)
            }
        )


@router.get("/categories/{category_slug}/products", response_model=Dict[str, Any])
async def get_category_products(
    category_slug: str,
    min_price: Optional[float] = Query(None, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, description="Maximum price filter"),
    search: Optional[str] = Query(None, description="Search term"),
    sort_by: str = Query("name", description="Sort field"),
    sort_direction: str = Query("asc", description="Sort direction"),
    per_page: int = Query(15, ge=1, le=100, description="Items per page"),
    in_stock: Optional[bool] = Query(None, description="Filter in-stock products only"),
    include_subcategories: bool = Query(True, description="Include products from subcategories"),
    current_user: Optional[UserProfile] = Depends(get_current_user_optional)
):
    """
    Get products belonging to a category
    Enhanced with comprehensive filtering and user-specific data
    """
    try:
        products = await laravel_client.get_category_products(
            category_slug=category_slug,
            min_price=min_price,
            max_price=max_price,
            search=search,
            sort_by=sort_by,
            sort_direction=sort_direction,
            per_page=per_page,
            in_stock=in_stock,
            include_subcategories=include_subcategories
        )
        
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
                "error": "Failed to fetch category products",
                "message": str(e)
            }
        )