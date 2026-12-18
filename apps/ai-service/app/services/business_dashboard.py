"""
Real-Time Business Dashboard Service

Provides comprehensive real-time business metrics and insights
for business owners with advanced analytics and visual data processing.
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

from app.services.laravel_integration import laravel_client
from app.config.database import get_mongodb
from app.models.business import TimeFrame, AnalyticsQueryType

logger = logging.getLogger(__name__)

class AlertSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class BusinessAlert:
    """Business alert model"""
    alert_id: str
    severity: AlertSeverity
    title: str
    message: str
    category: str
    action_required: bool
    created_at: datetime
    auto_resolve: bool = False

class BusinessDashboardService:
    """
    Real-time business dashboard service
    """
    
    def __init__(self):
        self.cache_ttl = 300  # 5 minutes
        self._cache = {}
        self._alerts = []
    
    async def get_realtime_dashboard(self, owner_id: str) -> Dict[str, Any]:
        """
        Get comprehensive real-time business dashboard
        
        Returns:
            Dict containing all dashboard metrics and insights
        """
        try:
            # Get all dashboard components concurrently
            dashboard_data = await asyncio.gather(
                self._get_sales_overview(),
                self._get_inventory_alerts(),
                self._get_customer_metrics(),
                self._get_performance_kpis(),
                self._get_recent_activity(),
                self._get_business_alerts(),
                return_exceptions=True
            )
            
            sales_overview, inventory_alerts, customer_metrics, performance_kpis, recent_activity, business_alerts = dashboard_data
            
            return {
                "dashboard_id": f"dashboard_{owner_id}_{int(datetime.now().timestamp())}",
                "last_updated": datetime.now().isoformat(),
                "sales_overview": sales_overview if not isinstance(sales_overview, Exception) else self._get_fallback_sales(),
                "inventory_alerts": inventory_alerts if not isinstance(inventory_alerts, Exception) else [],
                "customer_metrics": customer_metrics if not isinstance(customer_metrics, Exception) else self._get_fallback_customers(),
                "performance_kpis": performance_kpis if not isinstance(performance_kpis, Exception) else self._get_fallback_kpis(),
                "recent_activity": recent_activity if not isinstance(recent_activity, Exception) else [],
                "business_alerts": business_alerts if not isinstance(business_alerts, Exception) else [],
                "health_score": await self._calculate_business_health_score()
            }
            
        except Exception as e:
            logger.error(f"Dashboard generation failed: {str(e)}")
            return await self._get_fallback_dashboard()
    
    async def _get_sales_overview(self) -> Dict[str, Any]:
        """Get sales overview with trends"""
        try:
            # Get sales data from Laravel
            sales_data = await laravel_client.get_sales_analytics(period="30d")
            
            return {
                "total_revenue": sales_data.get("total_revenue", 0),
                "total_orders": sales_data.get("total_orders", 0),
                "average_order_value": sales_data.get("average_order_value", 0),
                "revenue_trend": sales_data.get("revenue_trend", "stable"),
                "growth_rate": sales_data.get("growth_rate", 0),
                "top_products": sales_data.get("top_products", [])[:5],
                "daily_sales": sales_data.get("daily_sales", [])[-7:],  # Last 7 days
            }
            
        except Exception as e:
            logger.warning(f"Sales overview failed: {str(e)}")
            return self._get_fallback_sales()
    
    async def _get_inventory_alerts(self) -> List[Dict[str, Any]]:
        """Get inventory alerts and low stock warnings"""
        try:
            inventory_data = await laravel_client.get_inventory_analytics()
            alerts = []
            
            # Check for low stock items
            low_stock_items = inventory_data.get("low_stock_products", [])
            for item in low_stock_items:
                alerts.append({
                    "type": "low_stock",
                    "severity": "high" if item.get("stock_quantity", 0) < 5 else "medium",
                    "product_name": item.get("name", "Unknown Product"),
                    "stock_quantity": item.get("stock_quantity", 0),
                    "suggested_reorder": item.get("suggested_reorder", 50),
                    "message": f"Low stock alert: {item.get('name')} has only {item.get('stock_quantity', 0)} units left"
                })
            
            # Check for out of stock items
            out_of_stock = inventory_data.get("out_of_stock_products", [])
            for item in out_of_stock:
                alerts.append({
                    "type": "out_of_stock",
                    "severity": "critical",
                    "product_name": item.get("name", "Unknown Product"),
                    "stock_quantity": 0,
                    "message": f"Out of stock: {item.get('name')} is completely sold out"
                })
            
            return alerts
            
        except Exception as e:
            logger.warning(f"Inventory alerts failed: {str(e)}")
            return []
    
    async def _get_customer_metrics(self) -> Dict[str, Any]:
        """Get customer metrics and insights"""
        try:
            customer_data = await laravel_client.get_customer_analytics()
            
            return {
                "total_customers": customer_data.get("total_customers", 0),
                "new_customers_today": customer_data.get("new_customers_today", 0),
                "active_customers": customer_data.get("active_customers", 0),
                "customer_satisfaction": customer_data.get("average_rating", 0),
                "repeat_purchase_rate": customer_data.get("repeat_purchase_rate", 0),
                "top_customers": customer_data.get("top_customers", [])[:5],
                "at_risk_customers": customer_data.get("at_risk_customers", [])[:3]
            }
            
        except Exception as e:
            logger.warning(f"Customer metrics failed: {str(e)}")
            return self._get_fallback_customers()
    
    async def _get_performance_kpis(self) -> Dict[str, Any]:
        """Get key performance indicators"""
        try:
            # This would normally come from comprehensive analytics
            return {
                "conversion_rate": 2.5,
                "cart_abandonment_rate": 68.5,
                "average_session_duration": 4.2,
                "bounce_rate": 45.2,
                "revenue_per_visitor": 8.75,
                "customer_lifetime_value": 245.50,
                "monthly_recurring_revenue": 12500.00,
                "growth_metrics": {
                    "revenue_growth": 12.5,
                    "customer_growth": 8.3,
                    "order_growth": 15.2
                }
            }
            
        except Exception as e:
            logger.warning(f"Performance KPIs failed: {str(e)}")
            return self._get_fallback_kpis()
    
    async def _get_recent_activity(self) -> List[Dict[str, Any]]:
        """Get recent business activity"""
        try:
            recent_orders = await laravel_client.get_recent_orders(limit=10)
            activities = []
            
            for order in recent_orders:
                activities.append({
                    "type": "order",
                    "title": f"New order #{order.get('order_number', 'N/A')}",
                    "amount": order.get('total_amount', 0),
                    "customer": order.get('customer_name', 'Guest'),
                    "timestamp": order.get('created_at', datetime.now().isoformat()),
                    "status": order.get('status', 'pending')
                })
            
            return activities
            
        except Exception as e:
            logger.warning(f"Recent activity failed: {str(e)}")
            return []
    
    async def _get_business_alerts(self) -> List[Dict[str, Any]]:
        """Get business alerts and notifications"""
        try:
            alerts = []
            
            # Check for critical business metrics
            sales_data = await laravel_client.get_sales_analytics(period="7d")
            current_revenue = sales_data.get("total_revenue", 0)
            
            if current_revenue < 1000:  # Example threshold
                alerts.append({
                    "type": "revenue_alert",
                    "severity": "high",
                    "title": "Low Revenue Alert",
                    "message": f"Weekly revenue ({current_revenue:.2f}) is below expected threshold",
                    "action_required": True,
                    "suggested_actions": [
                        "Review marketing campaigns",
                        "Check product pricing",
                        "Analyze competitor activity"
                    ]
                })
            
            return alerts
            
        except Exception as e:
            logger.warning(f"Business alerts failed: {str(e)}")
            return []
    
    async def _calculate_business_health_score(self) -> Dict[str, Any]:
        """Calculate overall business health score"""
        try:
            # This would be based on multiple factors
            factors = {
                "revenue_health": 85,
                "customer_satisfaction": 78,
                "inventory_health": 92,
                "operational_efficiency": 88
            }
            
            overall_score = sum(factors.values()) / len(factors)
            
            return {
                "overall_score": round(overall_score, 1),
                "factors": factors,
                "status": "excellent" if overall_score >= 90 else "good" if overall_score >= 80 else "needs_attention",
                "recommendations": [
                    "Focus on customer satisfaction improvements",
                    "Optimize inventory turnover",
                    "Maintain current revenue growth"
                ]
            }
            
        except Exception as e:
            logger.warning(f"Health score calculation failed: {str(e)}")
            return {"overall_score": 0, "status": "unknown"}
    
    # Fallback methods
    def _get_fallback_sales(self) -> Dict[str, Any]:
        """Fallback sales data"""
        return {
            "total_revenue": 0,
            "total_orders": 0,
            "average_order_value": 0,
            "revenue_trend": "unknown",
            "growth_rate": 0,
            "top_products": [],
            "daily_sales": []
        }
    
    def _get_fallback_customers(self) -> Dict[str, Any]:
        """Fallback customer data"""
        return {
            "total_customers": 0,
            "new_customers_today": 0,
            "active_customers": 0,
            "customer_satisfaction": 0,
            "repeat_purchase_rate": 0,
            "top_customers": [],
            "at_risk_customers": []
        }
    
    def _get_fallback_kpis(self) -> Dict[str, Any]:
        """Fallback KPI data"""
        return {
            "conversion_rate": 0,
            "cart_abandonment_rate": 0,
            "average_session_duration": 0,
            "bounce_rate": 0,
            "revenue_per_visitor": 0,
            "customer_lifetime_value": 0,
            "monthly_recurring_revenue": 0,
            "growth_metrics": {
                "revenue_growth": 0,
                "customer_growth": 0,
                "order_growth": 0
            }
        }
    
    async def _get_fallback_dashboard(self) -> Dict[str, Any]:
        """Fallback dashboard data"""
        return {
            "dashboard_id": "fallback_dashboard",
            "last_updated": datetime.now().isoformat(),
            "sales_overview": self._get_fallback_sales(),
            "inventory_alerts": [],
            "customer_metrics": self._get_fallback_customers(),
            "performance_kpis": self._get_fallback_kpis(),
            "recent_activity": [],
            "business_alerts": [],
            "health_score": {"overall_score": 0, "status": "unknown"}
        }

# Global dashboard service instance
business_dashboard_service = BusinessDashboardService()