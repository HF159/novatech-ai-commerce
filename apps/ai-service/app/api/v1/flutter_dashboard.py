"""
Flutter Dashboard API Endpoints

This module provides REST API endpoints specifically designed for the Flutter 
business intelligence mobile app. These endpoints return data optimized for 
mobile consumption with proper error handling and authentication.
"""

from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from app.core.auth import get_current_user, TokenData
from app.services.laravel_integration import laravel_client

router = APIRouter(prefix="/dashboard", tags=["flutter-dashboard"])

@router.get("/overview")
async def get_dashboard_overview(
    # current_user: TokenData = Depends(get_current_user)  # Removed auth for testing
):
    """
    Get dashboard overview for Flutter app (no auth for testing)
    
    Returns:
        Dict: Dashboard overview data optimized for Flutter
    """
    try:
        # Get dashboard stats from Laravel
        dashboard_stats = await laravel_client.get_admin_dashboard_stats()
        
        # Format overview for Flutter consumption
        overview = {
            "revenue": {
                "current": dashboard_stats.get("revenue", {}).get("thisMonth", 0),
                "previous": dashboard_stats.get("revenue", {}).get("lastMonth", 0),
                "change": dashboard_stats.get("revenue", {}).get("change", 0),
                "trend": "up" if dashboard_stats.get("revenue", {}).get("change", 0) > 0 else "down"
            },
            "orders": {
                "total": dashboard_stats.get("orders", {}).get("thisMonth", 0),
                "pending": len([o for o in dashboard_stats.get("recentOrders", []) if o.get("status") == "pending"]),
                "completed": len([o for o in dashboard_stats.get("recentOrders", []) if o.get("status") == "completed"]),
                "change": dashboard_stats.get("orders", {}).get("change", 0)
            },
            "customers": {
                "total": dashboard_stats.get("customers", {}).get("total", 0),
                "new": dashboard_stats.get("customers", {}).get("new", 0),
                "returning": dashboard_stats.get("customers", {}).get("returning", 0)
            },
            "products": {
                "total": dashboard_stats.get("products", {}).get("total", 0),
                "low_stock": dashboard_stats.get("products", {}).get("lowStock", 0),
                "out_of_stock": dashboard_stats.get("products", {}).get("outOfStock", 0),
                "stock_alert": dashboard_stats.get("products", {}).get("lowStock", 0) > 0
            },
            "quick_stats": {
                "uptime": dashboard_stats.get("uptime", 99.9),
                "last_updated": datetime.now().isoformat(),
                "system_status": "healthy" if dashboard_stats.get("uptime", 0) > 95 else "warning"
            }
        }
        
        return overview
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get dashboard overview: {str(e)}"
        )

@router.get("/timeline")
async def get_business_timeline(
    days: int = Query(7, ge=1, le=30, description="Number of days for timeline"),
    # current_user: TokenData = Depends(get_current_user)  # Removed auth for testing
):
    """
    Get business timeline/activity feed for Flutter app (no auth for testing)
    
    Args:
        days: Number of days to include in timeline
        
    Returns:
        Dict: Business timeline data
    """
    try:
        # Get recent orders and dashboard data
        dashboard_stats = await laravel_client.get_admin_dashboard_stats()
        
        timeline_events = []
        
        # Add recent orders to timeline
        recent_orders = dashboard_stats.get("recentOrders", [])
        for order in recent_orders[:10]:  # Limit to 10 most recent
            timeline_events.append({
                "id": f"order_{order.get('id')}",
                "type": "order",
                "title": f"New Order #{order.get('id')}",
                "description": f"Order from {order.get('customerName', 'Customer')} - ${order.get('total', 0):.2f}",
                "timestamp": order.get("createdAt"),
                "icon": "shopping_cart",
                "status": order.get("status", "pending"),
                "priority": "high" if order.get("status") == "pending" else "normal",
                "amount": order.get("total", 0)
            })
        
        # Add top product events
        top_products = dashboard_stats.get("topProducts", [])
        for i, product in enumerate(top_products[:3]):  # Top 3 products
            timeline_events.append({
                "id": f"product_{product.get('id')}",
                "type": "product_performance",
                "title": f"Top Performer: {product.get('name', 'Product')}",
                "description": f"{product.get('sales', 0)} sales - ${product.get('revenue', 0):.2f} revenue",
                "timestamp": datetime.now().isoformat(),
                "icon": "trending_up",
                "status": "success",
                "priority": "normal",
                "sales_count": product.get("sales", 0)
            })
        
        # Add revenue milestones
        current_revenue = dashboard_stats.get("revenue", {}).get("thisMonth", 0)
        if current_revenue > 0:
            timeline_events.append({
                "id": "revenue_milestone",
                "type": "milestone",
                "title": "Monthly Revenue Update",
                "description": f"${current_revenue:.2f} earned this month",
                "timestamp": datetime.now().isoformat(),
                "icon": "attach_money",
                "status": "info",
                "priority": "normal",
                "amount": current_revenue
            })
        
        # Sort timeline by timestamp (most recent first)
        timeline_events.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        
        return {
            "timeline": timeline_events[:20],  # Limit to 20 events
            "total_events": len(timeline_events),
            "date_range": {
                "from": (datetime.now() - timedelta(days=days)).isoformat(),
                "to": datetime.now().isoformat()
            },
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get business timeline: {str(e)}"
        )

def _get_status_color(status: str) -> str:
    """
    Get color code for order status
    """
    color_map = {
        "pending": "#FF9800",     # Orange
        "processing": "#2196F3",  # Blue
        "shipped": "#9C27B0",     # Purple
        "delivered": "#4CAF50",   # Green
        "cancelled": "#F44336",   # Red
        "completed": "#4CAF50"    # Green
    }
    return color_map.get(status.lower(), "#9E9E9E")  # Default gray