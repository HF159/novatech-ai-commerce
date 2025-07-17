"""
Mock Data Service

Provides sample data for testing when Laravel API is not available.
"""

from typing import Dict, List, Any

def get_mock_products(limit: int = 10) -> Dict[str, Any]:
    """Mock product search results"""
    products = [
        {
            "id": 1,
            "name": "iPhone 15",
            "slug": "iphone-15",
            "price": 999.99,
            "sale_price": 899.99,
            "stock_quantity": 50,
            "is_active": True,
            "featured": True,
            "images": ["https://example.com/iphone15.jpg"],
            "category": {
                "id": 1,
                "name": "Electronics"
            },
            "description": "Latest iPhone with advanced features",
            "average_rating": 4.5,
            "reviews_count": 128
        },
        {
            "id": 2,
            "name": "MacBook Pro",
            "slug": "macbook-pro",
            "price": 1999.99,
            "sale_price": None,
            "stock_quantity": 25,
            "is_active": True,
            "featured": False,
            "images": ["https://example.com/macbook.jpg"],
            "category": {
                "id": 2,
                "name": "Computers"
            },
            "description": "Professional laptop for developers",
            "average_rating": 4.7,
            "reviews_count": 89
        },
        {
            "id": 3,
            "name": "AirPods Pro",
            "slug": "airpods-pro",
            "price": 249.99,
            "sale_price": 199.99,
            "stock_quantity": 100,
            "is_active": True,
            "featured": True,
            "images": ["https://example.com/airpods.jpg"],
            "category": {
                "id": 3,
                "name": "Audio"
            },
            "description": "Wireless earbuds with noise cancellation",
            "average_rating": 4.3,
            "reviews_count": 245
        }
    ]
    
    return {
        "data": products[:limit],
        "products": products[:limit],
        "meta": {
            "total": len(products),
            "per_page": limit,
            "current_page": 1
        }
    }

def get_mock_categories() -> Dict[str, Any]:
    """Mock categories"""
    categories = [
        {
            "id": 1,
            "name": "Electronics",
            "slug": "electronics",
            "description": "Electronic devices and gadgets",
            "products_count": 25,
            "children": [
                {
                    "id": 2,
                    "name": "Smartphones",
                    "slug": "smartphones",
                    "products_count": 10
                },
                {
                    "id": 3,
                    "name": "Audio",
                    "slug": "audio",
                    "products_count": 8
                }
            ]
        },
        {
            "id": 4,
            "name": "Computers",
            "slug": "computers",
            "description": "Laptops and desktops",
            "products_count": 15,
            "children": []
        }
    ]
    
    return {
        "data": categories,
        "categories": categories,
        "meta": {
            "total": len(categories),
            "hierarchy": True
        }
    }

def get_mock_product_details(slug: str) -> Dict[str, Any]:
    """Mock product details"""
    products = {
        "iphone-15": {
            "id": 1,
            "name": "iPhone 15",
            "slug": "iphone-15",
            "description": "Latest iPhone with advanced features including A17 chip, improved camera system, and USB-C",
            "price": 999.99,
            "sale_price": 899.99,
            "stock_quantity": 50,
            "average_rating": 4.5,
            "reviews_count": 128,
            "category": {
                "id": 1,
                "name": "Electronics"
            },
            "images": ["https://example.com/iphone15-1.jpg", "https://example.com/iphone15-2.jpg"],
            "is_active": True,
            "featured": True
        },
        "macbook-pro": {
            "id": 2,
            "name": "MacBook Pro",
            "slug": "macbook-pro",
            "description": "Professional laptop with M3 chip, perfect for developers and creative professionals",
            "price": 1999.99,
            "sale_price": None,
            "stock_quantity": 25,
            "average_rating": 4.7,
            "reviews_count": 89,
            "category": {
                "id": 2,
                "name": "Computers"
            },
            "images": ["https://example.com/macbook-1.jpg"],
            "is_active": True,
            "featured": False
        }
    }
    
    return products.get(slug, {})

def get_mock_cart() -> Dict[str, Any]:
    """Mock cart contents"""
    return {
        "items": [
            {
                "id": 1,
                "product_id": 1,
                "quantity": 2,
                "unit_price": 899.99,
                "subtotal": 1799.98,
                "product": {
                    "id": 1,
                    "name": "iPhone 15",
                    "price": 899.99,
                    "image_url": "https://example.com/iphone15.jpg"
                }
            }
        ],
        "totals": {
            "subtotal": 1799.98,
            "total": 1799.98,
            "item_count": 2,
            "items_total": 1
        },
        "meta": {
            "currency": "USD"
        }
    }

def get_mock_orders() -> Dict[str, Any]:
    """Mock order history"""
    return {
        "data": [
            {
                "id": 1,
                "order_number": "ORD-2023-001",
                "status": "delivered",
                "status_label": "Delivered",
                "total_amount": 299.98,
                "items_count": 1,
                "created_at": "2023-12-01T10:00:00Z"
            },
            {
                "id": 2,
                "order_number": "ORD-2023-002",
                "status": "pending",
                "status_label": "Pending",
                "total_amount": 1999.99,
                "items_count": 1,
                "created_at": "2023-12-10T15:30:00Z"
            }
        ],
        "orders": [
            {
                "id": 1,
                "order_number": "ORD-2023-001",
                "status": "delivered",
                "total_amount": 299.98
            },
            {
                "id": 2,
                "order_number": "ORD-2023-002",
                "status": "pending",
                "total_amount": 1999.99
            }
        ],
        "meta": {
            "total": 2,
            "per_page": 10
        }
    }

def get_mock_user_profile() -> Dict[str, Any]:
    """Mock user profile"""
    return {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com",
        "phone": "+1234567890",
        "role": "user",
        "cart_items_count": 2,
        "wishlist_count": 5,
        "orders_count": 12,
        "created_at": "2023-01-01T00:00:00Z"
    }

def get_mock_reviews(product_id: int) -> Dict[str, Any]:
    """Mock product reviews"""
    return {
        "data": [
            {
                "id": 1,
                "rating": 5,
                "title": "Great product!",
                "comment": "This product exceeded my expectations",
                "created_at": "2023-12-01T10:00:00Z",
                "user": {
                    "id": 1,
                    "name": "Jane Smith"
                }
            },
            {
                "id": 2,
                "rating": 4,
                "title": "Good value",
                "comment": "Quality product for the price",
                "created_at": "2023-11-28T14:20:00Z",
                "user": {
                    "id": 2,
                    "name": "Mike Johnson"
                }
            }
        ],
        "statistics": {
            "average_rating": 4.5,
            "total_reviews": 128,
            "rating_breakdown": {
                "5": {"rating": 5, "count": 80, "percentage": 63},
                "4": {"rating": 4, "count": 30, "percentage": 23},
                "3": {"rating": 3, "count": 10, "percentage": 8},
                "2": {"rating": 2, "count": 5, "percentage": 4},
                "1": {"rating": 1, "count": 3, "percentage": 2}
            }
        }
    }

# NEW MOCK FUNCTIONS FOR UPDATED API ENDPOINTS

def get_product_filters() -> Dict[str, Any]:
    """Mock product filters data"""
    return {
        "price_range": {
            "min": 10.00,
            "max": 2999.99
        },
        "categories": [
            {
                "id": 1,
                "name": "Electronics",
                "product_count": 150
            },
            {
                "id": 2,
                "name": "Computers",
                "product_count": 89
            },
            {
                "id": 3,
                "name": "Accessories",
                "product_count": 67
            }
        ],
        "brands": [
            {
                "name": "Apple",
                "product_count": 45
            },
            {
                "name": "Samsung",
                "product_count": 32
            },
            {
                "name": "Sony",
                "product_count": 28
            }
        ],
        "rating_options": [
            {"value": 4, "label": "4 stars & up", "count": 89},
            {"value": 3, "label": "3 stars & up", "count": 156},
            {"value": 2, "label": "2 stars & up", "count": 234}
        ]
    }

def search_products_advanced(query: str, **kwargs) -> Dict[str, Any]:
    """Mock advanced product search"""
    return {
        "data": get_mock_products(limit=kwargs.get("per_page", 15)),
        "meta": {
            "current_page": 1,
            "last_page": 10,
            "per_page": kwargs.get("per_page", 15),
            "total": 150,
            "from": 1,
            "to": 15
        },
        "filters_applied": {
            "query": query,
            "category_id": kwargs.get("category_id"),
            "min_price": kwargs.get("min_price"),
            "max_price": kwargs.get("max_price"),
            "sort_by": kwargs.get("sort_by", "name"),
            "sort_direction": kwargs.get("sort_direction", "asc")
        }
    }

def get_categories_navigation() -> List[Dict[str, Any]]:
    """Mock categories navigation"""
    return [
        {
            "id": 1,
            "name": "Electronics",
            "slug": "electronics",
            "icon": "electronics-icon",
            "children": [
                {
                    "id": 2,
                    "name": "Smartphones",
                    "slug": "smartphones"
                },
                {
                    "id": 3,
                    "name": "Tablets",
                    "slug": "tablets"
                }
            ]
        },
        {
            "id": 4,
            "name": "Computers",
            "slug": "computers",
            "icon": "computer-icon",
            "children": [
                {
                    "id": 5,
                    "name": "Laptops",
                    "slug": "laptops"
                },
                {
                    "id": 6,
                    "name": "Desktops",
                    "slug": "desktops"
                }
            ]
        }
    ]

def search_categories(query: str) -> Dict[str, Any]:
    """Mock category search"""
    return {
        "data": [
            {
                "id": 1,
                "name": "Electronics",
                "slug": "electronics",
                "description": "Electronic devices and gadgets",
                "products_count": 150
            },
            {
                "id": 2,
                "name": "Computers",
                "slug": "computers",
                "description": "Computing devices and accessories",
                "products_count": 89
            }
        ],
        "meta": {
            "current_page": 1,
            "total": 2
        }
    }

def sync_cart(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Mock cart sync"""
    return {
        "message": "Cart synced successfully",
        "items_synced": len(items),
        "conflicts_resolved": 0,
        "totals": {
            "subtotal": 299.97,
            "total": 329.97,
            "item_count": len(items)
        }
    }

def check_wishlist_product(product_id: str) -> Dict[str, Any]:
    """Mock wishlist check"""
    return {
        "in_wishlist": True,
        "wishlist_id": 1
    }

def get_admin_dashboard_stats() -> Dict[str, Any]:
    """Mock admin dashboard statistics"""
    return {
        "revenue": {
            "total": 125000.00,
            "this_month": 15000.00,
            "last_month": 12000.00,
            "growth_percentage": 25.0
        },
        "orders": {
            "total": 1250,
            "pending": 25,
            "processing": 45,
            "shipped": 30,
            "delivered": 1100,
            "cancelled": 50,
            "this_month": 150,
            "last_month": 120
        },
        "customers": {
            "total": 2500,
            "active": 1800,
            "new_this_month": 120,
            "new_last_month": 100
        },
        "products": {
            "total": 500,
            "active": 450,
            "out_of_stock": 25,
            "low_stock": 15
        },
        "recent_orders": [
            {
                "id": 1,
                "order_number": "ORD-2024-001",
                "customer_name": "John Doe",
                "total": 299.99,
                "status": "processing",
                "created_at": "2024-01-15T10:30:00Z"
            }
        ]
    }