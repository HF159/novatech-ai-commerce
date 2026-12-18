"""
Flutter Orders API Endpoints

Flutter-specific order management endpoints that integrate with Laravel backend.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime, timedelta

from app.core.auth import get_current_user, require_role, TokenData
from app.models.user import UserRole
from app.services.laravel_integration import laravel_client

router = APIRouter()

# Require admin or owner role for order management
get_business_user = require_role([UserRole.ADMIN, UserRole.OWNER])

@router.get("/current")
async def get_current_orders(
    status: Optional[str] = Query(None, description="Filter by order status"),
    limit: int = Query(20, ge=1, le=100, description="Number of orders to return"),
    # current_user: TokenData = Depends(get_business_user)  # Removed auth for testing
):
    """
    Get current orders in progress for Flutter app (no auth for testing)
    
    Args:
        status: Filter by order status (pending, processing, shipped)
        limit: Number of orders to return
        
    Returns:
        Dict: Current orders data
    """
    try:
        # Get orders from Laravel API
        params = {
            "per_page": limit,
            "sort_by": "created_at",
            "sort_direction": "desc"
        }
        
        if status:
            params["status"] = status
        
        # Use service token for admin access
        headers = laravel_client._get_service_headers()
        
        result = await laravel_client._make_request(
            "GET",
            "/api/admin/orders",
            headers=headers,
            params=params
        )
        
        # Extract orders data
        orders = result.get("orders", result.get("data", []))
        
        # Add Flutter-specific formatting
        formatted_orders = []
        for order in orders:
            formatted_order = {
                "id": order.get("id"),
                "order_number": order.get("order_number"),
                "customer_name": order.get("customer", {}).get("name", "Unknown"),
                "customer_email": order.get("customer", {}).get("email", ""),
                "total_amount": order.get("total_amount", 0.0),
                "status": order.get("status", "unknown"),
                "status_label": order.get("status_label", order.get("status", "").title()),
                "items_count": order.get("items_count", 0),
                "created_at": order.get("created_at"),
                "can_be_cancelled": order.get("status") in ["pending", "processing"],
                "urgency": "high" if order.get("status") == "pending" else "normal"
            }
            formatted_orders.append(formatted_order)
        
        return {
            "orders": formatted_orders,
            "total_orders": result.get("total", len(formatted_orders)),
            "current_page": result.get("currentPage", 1),
            "has_more": result.get("currentPage", 1) < result.get("totalPages", 1),
            "filters_applied": {"status": status} if status else {},
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get current orders: {str(e)}"
        )

@router.get("/order/{order_id}")
async def get_order_details(
    order_id: str,
    # current_user: TokenData = Depends(get_business_user)  # Removed auth for testing
):
    """
    Get detailed order information for Flutter app (no auth for testing)
    
    Args:
        order_id: Order ID or order number
        
    Returns:
        Dict: Detailed order information
    """
    try:
        # Get order details from Laravel API
        headers = laravel_client._get_service_headers()
        
        result = await laravel_client._make_request(
            "GET",
            f"/api/admin/orders/{order_id}",
            headers=headers
        )
        
        order = result.get("order", result.get("data", {}))
        
        if not order:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )
        
        # Format for Flutter
        formatted_order = {
            "id": order.get("id"),
            "order_number": order.get("order_number"),
            "customer": {
                "name": order.get("customer", {}).get("name", "Unknown"),
                "email": order.get("customer", {}).get("email", ""),
                "phone": order.get("customer", {}).get("phone", "")
            },
            "status": order.get("status"),
            "status_label": order.get("status_label", order.get("status", "").title()),
            "total_amount": order.get("total_amount", 0.0),
            "items": order.get("items", []),
            "items_count": len(order.get("items", [])),
            "shipping_address": order.get("shipping_address", {}),
            "billing_address": order.get("billing_address", {}),
            "payment_method": order.get("payment_method", ""),
            "notes": order.get("notes", ""),
            "created_at": order.get("created_at"),
            "updated_at": order.get("updated_at"),
            "timeline": [
                {
                    "status": "created",
                    "timestamp": order.get("created_at"),
                    "description": "Order placed"
                },
                {
                    "status": order.get("status"),
                    "timestamp": order.get("updated_at"),
                    "description": f"Order {order.get('status', 'updated')}"
                }
            ]
        }
        
        return formatted_order
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get order details: {str(e)}"
        )

@router.patch("/order/{order_id}/status")
async def update_order_status(
    order_id: str,
    status: str = Query(..., description="New order status"),
    # current_user: TokenData = Depends(get_business_user)  # Removed auth for testing
):
    """
    Update order status from Flutter app (no auth for testing)
    
    Args:
        order_id: Order ID or order number
        status: New order status
        
    Returns:
        Dict: Updated order information
    """
    try:
        # Valid order statuses
        valid_statuses = ["pending", "processing", "shipped", "delivered", "cancelled"]
        
        if status not in valid_statuses:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status. Must be one of: {valid_statuses}"
            )
        
        # Update order status via Laravel API
        headers = laravel_client._get_service_headers()
        data = {"status": status}
        
        result = await laravel_client._make_request(
            "PATCH",
            f"/api/admin/orders/{order_id}/status",
            headers=headers,
            json_data=data
        )
        
        return {
            "success": True,
            "message": f"Order status updated to {status}",
            "order": result.get("order", {}),
            "updated_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update order status: {str(e)}"
        )

@router.get("/stats")
async def get_order_statistics(
    date_from: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    date_to: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    # current_user: TokenData = Depends(get_business_user)  # Removed auth for testing
):
    """
    Get order statistics for Flutter dashboard (no auth for testing)
    
    Args:
        date_from: Start date for statistics
        date_to: End date for statistics
        
    Returns:
        Dict: Order statistics
    """
    try:
        # Get order statistics from Laravel API
        params = {}
        if date_from:
            params["date_from"] = date_from
        if date_to:
            params["date_to"] = date_to
        
        headers = laravel_client._get_service_headers()
        
        # Get dashboard stats
        dashboard_stats = await laravel_client.get_admin_dashboard_stats()
        
        # Format for Flutter
        return {
            "total_orders": dashboard_stats.get("orders", {}).get("thisMonth", 0),
            "pending_orders": len([
                o for o in dashboard_stats.get("recentOrders", [])
                if o.get("status") == "pending"
            ]),
            "processing_orders": len([
                o for o in dashboard_stats.get("recentOrders", [])
                if o.get("status") == "processing"
            ]),
            "completed_orders": len([
                o for o in dashboard_stats.get("recentOrders", [])
                if o.get("status") in ["delivered", "completed"]
            ]),
            "cancelled_orders": len([
                o for o in dashboard_stats.get("recentOrders", [])
                if o.get("status") == "cancelled"
            ]),
            "total_revenue": dashboard_stats.get("revenue", {}).get("thisMonth", 0.0),
            "revenue_change": dashboard_stats.get("revenue", {}).get("change", 0.0),
            "orders_change": dashboard_stats.get("orders", {}).get("change", 0.0),
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get order statistics: {str(e)}"
        )

@router.get("/recent")
async def get_recent_orders(
    limit: int = Query(10, ge=1, le=50, description="Number of recent orders"),
    current_user: TokenData = Depends(get_business_user)
):
    """
    Get recent orders for Flutter quick view
    
    Args:
        limit: Number of recent orders to return
        current_user: Authenticated admin user
        
    Returns:
        Dict: Recent orders
    """
    try:
        # Get recent orders from Laravel API
        dashboard_stats = await laravel_client.get_admin_dashboard_stats()
        recent_orders = dashboard_stats.get("recentOrders", [])
        
        # Limit results
        limited_orders = recent_orders[:limit]
        
        # Format for Flutter
        formatted_orders = []
        for order in limited_orders:
            formatted_order = {
                "id": order.get("id"),
                "order_number": f"ORD-{order.get('id', '000')}",
                "customer_name": order.get("customerName", "Unknown"),
                "total": order.get("total", 0.0),
                "status": order.get("status", "unknown"),
                "created_at": order.get("createdAt"),
                "time_ago": _calculate_time_ago(order.get("createdAt"))
            }
            formatted_orders.append(formatted_order)
        
        return {
            "recent_orders": formatted_orders,
            "total_showing": len(formatted_orders),
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get recent orders: {str(e)}"
        )

def _calculate_time_ago(timestamp_str: str) -> str:
    """Calculate human-readable time ago from timestamp"""
    try:
        # Parse timestamp
        if timestamp_str:
            timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            now = datetime.now()
            diff = now - timestamp
            
            if diff.days > 0:
                return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
            elif diff.seconds > 3600:
                hours = diff.seconds // 3600
                return f"{hours} hour{'s' if hours > 1 else ''} ago"
            elif diff.seconds > 60:
                minutes = diff.seconds // 60
                return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
            else:
                return "Just now"
    except Exception:
        pass
    
    return "Unknown"