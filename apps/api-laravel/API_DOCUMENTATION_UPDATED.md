# Laravel E-Commerce API Documentation (Updated)

## Overview

This documentation covers all API endpoints for the Laravel E-Commerce application. The API follows RESTful conventions and uses JSON for request/response data exchange.

### Base URL
```
http://localhost:8000/api
```

### Authentication
The API uses Laravel Sanctum for authentication. Most endpoints require authentication via Bearer token.

```
Authorization: Bearer {your-token-here}
```

### Response Format
All API responses follow a consistent JSON format:

```json
{
  "data": {}, // or []
  "message": "Success message",
  "meta": {},
  "errors": {}
}
```

---

## 🏥 Health Check Endpoints

### GET /health
**Description:** Basic API health check  
**Access:** Public  
**Response (200):**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "database": "connected"
}
```

### GET /health/detailed
**Description:** Comprehensive health check with all components  
**Access:** Public  
**Response (200):**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "checks": {
    "database": {
      "status": "healthy",
      "response_time": "2ms"
    },
    "cache": {
      "status": "healthy",
      "response_time": "1ms"
    },
    "storage": {
      "status": "healthy",
      "writable": true
    }
  }
}
```

---

## 🔐 Authentication Endpoints

### POST /auth/register
**Description:** Register a new user account  
**Access:** Public  
**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "password123",
  "password_confirmation": "password123",
  "phone": "+1234567890"
}
```
**Response (201):**
```json
{
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "role": "user",
    "created_at": "2023-12-01T10:00:00Z"
  },
  "token": "1|abcdef...",
  "token_type": "Bearer"
}
```

### POST /auth/login
**Description:** Authenticate user and return access token  
**Access:** Public  
**Request Body:**
```json
{
  "email": "john@example.com",
  "password": "password123"
}
```
**Response (200):**
```json
{
  "message": "Login successful",
  "user": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "role": "user",
    "cart_items_count": 3,
    "wishlist_count": 5,
    "orders_count": 12
  },
  "token": "1|abcdef...",
  "token_type": "Bearer"
}
```

### POST /auth/logout
**Description:** Logout user and revoke current access token  
**Access:** Authenticated  
**Response (200):**
```json
{
  "message": "Logged out successfully"
}
```

### GET /auth/user
**Description:** Get authenticated user information  
**Access:** Authenticated  
**Response (200):**
```json
{
  "user": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "role": "user",
    "cart_items_count": 3,
    "wishlist_count": 5,
    "orders_count": 12,
    "created_at": "2023-12-01T10:00:00Z",
    "updated_at": "2023-12-01T10:00:00Z"
  }
}
```

### PUT /auth/profile
**Description:** Update user profile information  
**Access:** Authenticated  
**Request Body:**
```json
{
  "name": "John Smith",
  "email": "johnsmith@example.com",
  "phone": "+1234567890",
  "current_password": "currentpassword",
  "password": "newpassword123",
  "password_confirmation": "newpassword123"
}
```

### PUT /auth/password
**Description:** Change user password  
**Access:** Authenticated  
**Request Body:**
```json
{
  "current_password": "currentpassword",
  "password": "newpassword123",
  "password_confirmation": "newpassword123"
}
```

### POST /auth/forgot-password
**Description:** Send password reset email  
**Access:** Public  
**Request Body:**
```json
{
  "email": "john@example.com"
}
```

### POST /auth/reset-password
**Description:** Reset password using email token  
**Access:** Public  
**Request Body:**
```json
{
  "email": "john@example.com",
  "password": "newpassword123",
  "password_confirmation": "newpassword123",
  "token": "reset_token_here"
}
```

---

## 📦 Product Endpoints

### GET /products
**Description:** Get products with filtering and sorting  
**Access:** Public  
**Query Parameters:**
- `category_id` (integer): Filter by category ID
- `min_price` (float): Minimum price filter
- `max_price` (float): Maximum price filter
- `search` (string): Search term
- `sort_by` (string): Sort field (name, price, created_at, average_rating)
- `sort_direction` (string): Sort direction (asc, desc)
- `per_page` (integer): Items per page (1-100)
- `featured` (boolean): Filter featured products only
- `in_stock` (boolean): Filter in-stock products only

**Example Request:**
```
GET /products?category_id=1&min_price=100&max_price=1000&sort_by=price&sort_direction=asc&per_page=15
```

**Response (200):**
```json
{
  "data": [
    {
      "id": 1,
      "name": "iPhone 15",
      "slug": "iphone-15",
      "price": 999.99,
      "sale_price": 899.99,
      "stock_quantity": 50,
      "is_active": true,
      "featured": false,
      "images": ["url1", "url2"],
      "category": {
        "id": 1,
        "name": "Electronics"
      },
      "average_rating": 4.5,
      "reviews_count": 128
    }
  ],
  "meta": {
    "current_page": 1,
    "last_page": 10,
    "per_page": 15,
    "total": 150,
    "from": 1,
    "to": 15
  },
  "filters_applied": {
    "category_id": 1,
    "min_price": 100,
    "max_price": 1000,
    "sort_by": "price",
    "sort_direction": "asc"
  }
}
```

### GET /products/{slug}
**Description:** Get single product details  
**Access:** Public  
**Response (200):**
```json
{
  "data": {
    "id": 1,
    "name": "iPhone 15",
    "slug": "iphone-15",
    "description": "Latest iPhone with advanced features",
    "price": 999.99,
    "sale_price": 899.99,
    "stock_quantity": 50,
    "average_rating": 4.5,
    "reviews_count": 128,
    "category": {
      "id": 1,
      "name": "Electronics"
    },
    "images": ["url1", "url2"],
    "specifications": {
      "brand": "Apple",
      "model": "iPhone 15",
      "color": "Space Gray"
    }
  },
  "related_products": [
    {
      "id": 2,
      "name": "iPhone 14",
      "price": 799.99,
      "image": "url"
    }
  ],
  "review_statistics": {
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
```

### GET /products/search
**Description:** Search products with advanced filtering  
**Access:** Public  
**Query Parameters:**
- `q` (string, required): Search query
- `category_id` (integer): Filter by category ID
- `min_price` (float): Minimum price filter
- `max_price` (float): Maximum price filter
- `sort_by` (string): Sort field
- `sort_direction` (string): Sort direction
- `per_page` (integer): Items per page
- `featured` (boolean): Filter featured products
- `in_stock` (boolean): Filter in-stock products

### GET /products/filters
**Description:** Get available filter options  
**Access:** Public  
**Response (200):**
```json
{
  "data": {
    "price_range": {
      "min": 10.00,
      "max": 2999.99
    },
    "categories": [
      {
        "id": 1,
        "name": "Electronics",
        "product_count": 150
      }
    ],
    "brands": [
      {
        "name": "Apple",
        "product_count": 45
      }
    ],
    "rating_options": [
      {"value": 4, "label": "4 stars & up", "count": 89},
      {"value": 3, "label": "3 stars & up", "count": 156}
    ]
  }
}
```

### GET /products/featured
**Description:** Get featured products  
**Access:** Public  
**Query Parameters:**
- `limit` (integer): Number of products to return (max 50, default 10)

### GET /products/{productId}/related
**Description:** Get related products (React-specific endpoint)  
**Access:** Public  
**Response (200):**
```json
{
  "data": [
    {
      "id": 2,
      "name": "iPhone 14",
      "slug": "iphone-14",
      "price": 799.99,
      "sale_price": 699.99,
      "image": "url",
      "average_rating": 4.3,
      "reviews_count": 89
    }
  ],
  "meta": {
    "total": 6,
    "related_by": "category"
  }
}
```

### GET /products/{productId}/reviews
**Description:** Get product reviews  
**Access:** Public  
**Query Parameters:**
- `rating` (integer): Filter by rating (1-5)
- `sort_by` (string): Sort field (rating, created_at)
- `sort_direction` (string): Sort direction (asc, desc)
- `per_page` (integer): Items per page (1-50)

### GET /products/{productId}/can-review
**Description:** Check if user can review product  
**Access:** Authenticated  
**Response (200):**
```json
{
  "can_review": true,
  "has_reviewed": false,
  "has_purchased": true,
  "reason": "You can review this product"
}
```

---

## 🏷️ Category Endpoints

### GET /categories
**Description:** Get all categories with optional hierarchy  
**Access:** Public  
**Query Parameters:**
- `hierarchy` (boolean): Include category hierarchy (default: true)
- `include_empty` (boolean): Include categories without products (default: false)
- `per_page` (integer): Items per page

**Response (200):**
```json
{
  "data": [
    {
      "id": 1,
      "name": "Electronics",
      "slug": "electronics",
      "description": "Electronic devices and gadgets",
      "image_url": "https://example.com/category.jpg",
      "products_count": 25,
      "children": [
        {
          "id": 2,
          "name": "Smartphones",
          "slug": "smartphones",
          "products_count": 15
        }
      ]
    }
  ],
  "meta": {
    "total": 10,
    "hierarchy": true
  }
}
```

### GET /categories/{slug}
**Description:** Get single category details  
**Access:** Public  
**Response (200):**
```json
{
  "data": {
    "id": 1,
    "name": "Electronics",
    "slug": "electronics",
    "description": "Electronic devices and gadgets",
    "image_url": "https://example.com/category.jpg",
    "products_count": 25,
    "parent": null,
    "children": [
      {"id": 2, "name": "Smartphones", "slug": "smartphones"}
    ]
  },
  "hierarchy": [
    {"id": 1, "name": "Electronics", "slug": "electronics"}
  ],
  "meta": {
    "has_subcategories": true,
    "is_root": true
  }
}
```

### GET /categories/{slug}/products
**Description:** Get products belonging to a category  
**Access:** Public  
**Query Parameters:**
- `min_price` (float): Minimum price filter
- `max_price` (float): Maximum price filter
- `search` (string): Search term
- `sort_by` (string): Sort field
- `sort_direction` (string): Sort direction
- `per_page` (integer): Items per page
- `in_stock` (boolean): Filter in-stock products only
- `include_subcategories` (boolean): Include products from subcategories (default: true)

### GET /categories/tree
**Description:** Get complete category tree structure  
**Access:** Public  
**Response (200):**
```json
{
  "data": [
    {
      "id": 1,
      "name": "Electronics",
      "slug": "electronics",
      "children": [
        {
          "id": 2,
          "name": "Smartphones",
          "slug": "smartphones",
          "children": []
        }
      ]
    }
  ],
  "meta": {
    "total_categories": 15,
    "max_depth": 3
  }
}
```

### GET /categories/search
**Description:** Search categories  
**Access:** Public  
**Query Parameters:**
- `q` (string, required): Search query
- `per_page` (integer): Items per page

### GET /categories/navigation
**Description:** Get simplified category tree for navigation  
**Access:** Public  
**Response (200):**
```json
{
  "data": [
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
        }
      ]
    }
  ]
}
```

---

## 🛒 Shopping Cart Endpoints

### GET /cart
**Description:** Get user's cart items  
**Access:** Authenticated  
**Response (200):**
```json
{
  "items": [
    {
      "id": 1,
      "product_id": 1,
      "quantity": 2,
      "unit_price": 99.99,
      "subtotal": 199.98,
      "product": {
        "id": 1,
        "name": "iPhone 15",
        "slug": "iphone-15",
        "price": 99.99,
        "sale_price": 89.99,
        "image_url": "https://example.com/image.jpg",
        "stock_quantity": 50,
        "is_active": true
      }
    }
  ],
  "totals": {
    "subtotal": 199.98,
    "tax": 20.00,
    "total": 219.98,
    "item_count": 2,
    "items_total": 1
  },
  "meta": {
    "currency": "USD",
    "unavailable_items_removed": 0,
    "last_updated": "2024-01-15T10:30:00Z"
  }
}
```

### POST /cart
**Description:** Add item to cart  
**Access:** Authenticated  
**Request Body:**
```json
{
  "product_id": 1,
  "quantity": 2
}
```
**Response (201):**
```json
{
  "message": "Item added to cart successfully",
  "cart_item": {
    "id": 1,
    "product_id": 1,
    "quantity": 2,
    "unit_price": 99.99,
    "subtotal": 199.98
  },
  "action": "added",
  "cart_totals": {
    "subtotal": 199.98,
    "total": 219.98,
    "item_count": 2
  }
}
```

### PUT /cart/{id}
**Description:** Update cart item quantity  
**Access:** Authenticated  
**Request Body:**
```json
{
  "quantity": 3
}
```

### DELETE /cart/{id}
**Description:** Remove item from cart  
**Access:** Authenticated  
**Response (200):**
```json
{
  "message": "Item removed from cart successfully",
  "cart_totals": {
    "subtotal": 99.99,
    "total": 109.99,
    "item_count": 1
  }
}
```

### DELETE /cart
**Description:** Clear entire cart  
**Access:** Authenticated  
**Response (200):**
```json
{
  "message": "Cart cleared successfully",
  "items_removed": 3
}
```

### GET /cart/summary
**Description:** Get cart summary (count and total)  
**Access:** Authenticated  
**Response (200):**
```json
{
  "data": {
    "item_count": 3,
    "items_total": 2,
    "subtotal": 299.97,
    "total": 329.97,
    "has_items": true
  }
}
```

### POST /cart/validate
**Description:** Validate cart before checkout  
**Access:** Authenticated  
**Response (200):**
```json
{
  "valid": true,
  "issues": [],
  "totals": {
    "subtotal": 299.97,
    "total": 329.97
  },
  "items_validated": 3
}
```

### POST /cart/sync
**Description:** Sync cart items (React-specific for offline support)  
**Access:** Authenticated  
**Request Body:**
```json
{
  "items": [
    {
      "product_id": 1,
      "quantity": 2
    }
  ]
}
```

---

## 📋 Order Endpoints

### POST /orders
**Description:** Create new order from cart  
**Access:** Authenticated  
**Request Body:**
```json
{
  "shipping_address": {
    "name": "John Doe",
    "address_line_1": "123 Main St",
    "address_line_2": "Apt 4B",
    "city": "New York",
    "state": "NY",
    "postal_code": "10001",
    "country": "USA",
    "phone": "+1234567890"
  },
  "billing_address": {
    "name": "John Doe",
    "address_line_1": "123 Main St",
    "city": "New York",
    "state": "NY",
    "postal_code": "10001",
    "country": "USA"
  },
  "payment_method": "credit_card",
  "notes": "Leave at front door"
}
```
**Response (201):**
```json
{
  "message": "Order created successfully",
  "order": {
    "id": 1,
    "order_number": "ORD-2024-001",
    "status": "pending",
    "status_label": "Pending",
    "total_amount": 299.98,
    "items_count": 2,
    "shipping_address": {},
    "billing_address": {},
    "payment_method": "credit_card",
    "notes": "Leave at front door",
    "created_at": "2024-01-15T10:30:00Z",
    "items": [
      {
        "id": 1,
        "product_id": 1,
        "quantity": 2,
        "price": 99.99,
        "total": 199.98,
        "product": {
          "id": 1,
          "name": "iPhone 15",
          "slug": "iphone-15"
        }
      }
    ]
  }
}
```

### GET /orders
**Description:** Get user's order history  
**Access:** Authenticated  
**Query Parameters:**
- `status` (string): Filter by order status (pending, processing, shipped, delivered, cancelled)
- `per_page` (integer): Items per page (1-100)
- `sort_by` (string): Sort field (created_at, total_amount, status)
- `sort_direction` (string): Sort direction (asc, desc)

### GET /orders/{orderNumber}
**Description:** Get order details  
**Access:** Authenticated  
**Response (200):**
```json
{
  "data": {
    "id": 1,
    "order_number": "ORD-2024-001",
    "status": "pending",
    "status_label": "Pending",
    "total_amount": 299.98,
    "items_count": 2,
    "can_be_cancelled": true,
    "shipping_address": {},
    "billing_address": {},
    "formatted_shipping_address": "John Doe\n123 Main St\nApt 4B\nNew York, NY 10001\nUSA",
    "payment_method": "credit_card",
    "notes": "Leave at front door",
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z",
    "items": [
      {
        "id": 1,
        "product_id": 1,
        "quantity": 2,
        "price": 99.99,
        "total": 199.98,
        "product": {
          "id": 1,
          "name": "iPhone 15",
          "slug": "iphone-15",
          "image_url": "url"
        }
      }
    ]
  }
}
```

### POST /orders/{orderNumber}/cancel
**Description:** Cancel an order  
**Access:** Authenticated  
**Response (200):**
```json
{
  "message": "Order cancelled successfully",
  "order": {
    "id": 1,
    "order_number": "ORD-2024-001",
    "status": "cancelled",
    "status_label": "Cancelled"
  }
}
```

### GET /orders/stats
**Description:** Get user order statistics  
**Access:** Authenticated  
**Response (200):**
```json
{
  "data": {
    "total_orders": 15,
    "pending_orders": 2,
    "processing_orders": 1,
    "shipped_orders": 2,
    "delivered_orders": 10,
    "cancelled_orders": 0,
    "total_spent": 2499.85,
    "recent_orders": 3,
    "average_order_value": 166.66
  }
}
```

### GET /users/{user_id}/orders
**Description:** Get orders by user ID (React-specific endpoint)  
**Access:** Authenticated  
**Query Parameters:**
- `per_page` (integer): Items per page
- `status` (string): Filter by status

### PATCH /orders/{id}/status
**Description:** Update order status (user-limited)  
**Access:** Authenticated  
**Request Body:**
```json
{
  "status": "cancelled"
}
```

---

## ❤️ Wishlist Endpoints

### GET /wishlist
**Description:** Get user's wishlist  
**Access:** Authenticated  
**Response (200):**
```json
{
  "data": [
    {
      "id": 1,
      "product_id": 1,
      "created_at": "2024-01-15T10:30:00Z",
      "product": {
        "id": 1,
        "name": "iPhone 15",
        "slug": "iphone-15",
        "price": 999.99,
        "sale_price": 899.99,
        "image_url": "https://example.com/image.jpg",
        "stock_quantity": 50,
        "is_in_stock": true,
        "average_rating": 4.5,
        "reviews_count": 128
      }
    }
  ],
  "meta": {
    "total": 10,
    "unavailable_items_removed": 0
  }
}
```

### POST /wishlist
**Description:** Add product to wishlist  
**Access:** Authenticated  
**Request Body:**
```json
{
  "product_id": 1
}
```
**Response (201):**
```json
{
  "message": "Product added to wishlist successfully",
  "wishlist_item": {
    "id": 1,
    "product_id": 1,
    "created_at": "2024-01-15T10:30:00Z"
  }
}
```

### DELETE /wishlist/{id}
**Description:** Remove item from wishlist by wishlist item ID  
**Access:** Authenticated  
**Response (200):**
```json
{
  "message": "Item removed from wishlist successfully"
}
```

### DELETE /wishlist/product/{productId}
**Description:** Remove product from wishlist by product ID  
**Access:** Authenticated  
**Response (200):**
```json
{
  "message": "Product removed from wishlist successfully"
}
```

### POST /wishlist/{id}/move-to-cart
**Description:** Move wishlist item to cart  
**Access:** Authenticated  
**Request Body:**
```json
{
  "quantity": 1
}
```
**Response (200):**
```json
{
  "message": "Item moved to cart successfully",
  "cart_item": {
    "id": 1,
    "product_id": 1,
    "quantity": 1,
    "unit_price": 999.99,
    "subtotal": 999.99
  }
}
```

### DELETE /wishlist
**Description:** Clear entire wishlist  
**Access:** Authenticated  
**Response (200):**
```json
{
  "message": "Wishlist cleared successfully",
  "items_removed": 5
}
```

### GET /wishlist/check/{productId}
**Description:** Check if product is in wishlist  
**Access:** Authenticated  
**Response (200):**
```json
{
  "in_wishlist": true,
  "wishlist_id": 1
}
```

---

## ⭐ Review Endpoints

### GET /products/{productId}/reviews
**Description:** Get product reviews  
**Access:** Public  
**Query Parameters:**
- `rating` (integer): Filter by rating (1-5)
- `sort_by` (string): Sort field (rating, created_at, helpful_count)
- `sort_direction` (string): Sort direction (asc, desc)
- `per_page` (integer): Items per page (1-50)

**Response (200):**
```json
{
  "data": [
    {
      "id": 1,
      "rating": 5,
      "title": "Great product!",
      "comment": "This product exceeded my expectations",
      "helpful_count": 12,
      "created_at": "2024-01-15T10:30:00Z",
      "user": {
        "id": 1,
        "name": "John Doe",
        "verified_purchase": true
      }
    }
  ],
  "meta": {
    "current_page": 1,
    "last_page": 5,
    "per_page": 10,
    "total": 45
  },
  "statistics": {
    "average_rating": 4.2,
    "total_reviews": 45,
    "rating_breakdown": {
      "5": {"rating": 5, "count": 20, "percentage": 44},
      "4": {"rating": 4, "count": 15, "percentage": 33},
      "3": {"rating": 3, "count": 7, "percentage": 16},
      "2": {"rating": 2, "count": 2, "percentage": 4},
      "1": {"rating": 1, "count": 1, "percentage": 2}
    }
  }
}
```

### POST /products/{productId}/reviews
**Description:** Create product review  
**Access:** Authenticated  
**Request Body:**
```json
{
  "rating": 5,
  "title": "Great product!",
  "comment": "This product exceeded my expectations. Highly recommended!"
}
```
**Response (201):**
```json
{
  "message": "Review created successfully",
  "review": {
    "id": 1,
    "product_id": 1,
    "rating": 5,
    "title": "Great product!",
    "comment": "This product exceeded my expectations. Highly recommended!",
    "created_at": "2024-01-15T10:30:00Z"
  }
}
```

### PUT /reviews/{id}
**Description:** Update product review  
**Access:** Authenticated  
**Request Body:**
```json
{
  "rating": 4,
  "title": "Updated title",
  "comment": "Updated review comment"
}
```

### DELETE /reviews/{id}
**Description:** Delete product review  
**Access:** Authenticated  
**Response (200):**
```json
{
  "message": "Review deleted successfully"
}
```

### GET /reviews/my-reviews
**Description:** Get user's reviews  
**Access:** Authenticated  
**Query Parameters:**
- `per_page` (integer): Items per page
- `sort_by` (string): Sort field (created_at, rating)
- `sort_direction` (string): Sort direction

**Response (200):**
```json
{
  "data": [
    {
      "id": 1,
      "product_id": 1,
      "rating": 5,
      "title": "Great product!",
      "comment": "This product exceeded my expectations",
      "created_at": "2024-01-15T10:30:00Z",
      "product": {
        "id": 1,
        "name": "iPhone 15",
        "slug": "iphone-15",
        "image_url": "url"
      }
    }
  ],
  "meta": {
    "current_page": 1,
    "total": 10
  }
}
```

---

## 📁 File Upload Endpoints

### POST /upload/image
**Description:** Upload single image  
**Access:** Authenticated  
**Request Body (multipart/form-data):**
- `image` (file, required): Image file to upload
- `type` (string, required): Type of image (product, category, profile, review)
- `resize` (boolean): Whether to resize the image
- `width` (integer): Target width for resizing
- `height` (integer): Target height for resizing

**Response (200):**
```json
{
  "message": "Image uploaded successfully",
  "data": {
    "filename": "products/1640123456_image.jpg",
    "original_name": "image.jpg",
    "url": "http://localhost:8000/storage/products/1640123456_image.jpg",
    "size": 245760,
    "type": "image/jpeg",
    "dimensions": {
      "width": 800,
      "height": 600
    }
  }
}
```

### POST /upload/images/multiple
**Description:** Upload multiple images  
**Access:** Authenticated  
**Request Body (multipart/form-data):**
- `images[]` (files, required): Array of image files
- `type` (string, required): Type of images (product, category)
- `resize` (boolean): Whether to resize images

**Response (200):**
```json
{
  "message": "Images uploaded successfully",
  "data": {
    "uploaded": [
      {
        "filename": "products/1640123456_image1.jpg",
        "url": "http://localhost:8000/storage/products/1640123456_image1.jpg",
        "size": 245760
      }
    ],
    "failed": [],
    "total_uploaded": 3,
    "total_failed": 0
  }
}
```

### DELETE /upload/image
**Description:** Delete uploaded image  
**Access:** Authenticated  
**Request Body:**
```json
{
  "filename": "products/1640123456_image.jpg"
}
```
**Response (200):**
```json
{
  "message": "Image deleted successfully"
}
```

---

## 👨‍💼 Admin Endpoints

All admin endpoints require authentication and admin role.

### Admin Dashboard

#### GET /admin/dashboard/stats
**Description:** Get comprehensive dashboard statistics  
**Access:** Admin  
**Response (200):**
```json
{
  "data": {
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
}
```

### Admin Product Management

#### GET /admin/products
**Description:** Get all products for admin management  
**Access:** Admin  
**Query Parameters:**
- `search` (string): Search term
- `category_id` (integer): Filter by category
- `status` (string): Filter by status (active, inactive, out_of_stock)
- `per_page` (integer): Items per page
- `sort_by` (string): Sort field
- `sort_direction` (string): Sort direction

**Response (200):**
```json
{
  "products": [
    {
      "id": 1,
      "name": "iPhone 15",
      "slug": "iphone-15",
      "price": 999.99,
      "sale_price": 899.99,
      "stock_quantity": 50,
      "is_active": true,
      "featured": false,
      "created_at": "2024-01-15T10:30:00Z",
      "category": {
        "id": 1,
        "name": "Electronics"
      },
      "orders_count": 25,
      "total_sales": 22499.75
    }
  ],
  "total": 500,
  "totalPages": 50,
  "currentPage": 1,
  "perPage": 10
}
```

#### GET /admin/products/{id}
**Description:** Get product details for admin  
**Access:** Admin  
**Response (200):**
```json
{
  "data": {
    "id": 1,
    "name": "iPhone 15",
    "slug": "iphone-15",
    "description": "Latest iPhone with advanced features",
    "price": 999.99,
    "sale_price": 899.99,
    "stock_quantity": 50,
    "is_active": true,
    "featured": false,
    "images": ["url1", "url2"],
    "category": {
      "id": 1,
      "name": "Electronics"
    },
    "specifications": {},
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z",
    "stats": {
      "total_sales": 22499.75,
      "orders_count": 25,
      "average_rating": 4.5,
      "reviews_count": 128
    }
  }
}
```

#### POST /admin/products
**Description:** Create new product  
**Access:** Admin  
**Request Body:**
```json
{
  "name": "New Product",
  "slug": "new-product",
  "description": "Product description",
  "price": 199.99,
  "sale_price": 179.99,
  "stock_quantity": 100,
  "category_id": 1,
  "is_active": true,
  "featured": false,
  "images": ["url1", "url2"],
  "specifications": {
    "brand": "Apple",
    "model": "iPhone 15"
  }
}
```

#### PUT /admin/products/{id}
**Description:** Update product  
**Access:** Admin  
**Request Body:** Same as POST /admin/products

#### DELETE /admin/products/{id}
**Description:** Delete/deactivate product  
**Access:** Admin  
**Response (200):**
```json
{
  "message": "Product deleted successfully"
}
```

#### GET /admin/products/stats
**Description:** Get product statistics  
**Access:** Admin  
**Response (200):**
```json
{
  "data": {
    "total_products": 500,
    "active_products": 450,
    "inactive_products": 50,
    "out_of_stock": 25,
    "low_stock": 15,
    "featured_products": 20,
    "average_price": 199.99,
    "total_inventory_value": 99995.00
  }
}
```

#### POST /admin/products/bulk-update
**Description:** Bulk update products  
**Access:** Admin  
**Request Body:**
```json
{
  "product_ids": [1, 2, 3],
  "action": "activate", // or "deactivate", "feature", "unfeature"
  "data": {
    "is_active": true
  }
}
```

### Admin Category Management

#### GET /admin/categories/all
**Description:** Get all categories for admin  
**Access:** Admin  
**Query Parameters:**
- `include_products_count` (boolean): Include products count
- `per_page` (integer): Items per page

#### GET /admin/categories/{id}
**Description:** Get category details  
**Access:** Admin

#### POST /admin/categories
**Description:** Create new category  
**Access:** Admin  
**Request Body:**
```json
{
  "name": "New Category",
  "slug": "new-category",
  "description": "Category description",
  "parent_id": null,
  "image_url": "https://example.com/image.jpg",
  "is_active": true
}
```

#### PUT /admin/categories/{id}
**Description:** Update category  
**Access:** Admin

#### DELETE /admin/categories/{id}
**Description:** Delete category  
**Access:** Admin

#### GET /admin/categories/tree
**Description:** Get category tree structure  
**Access:** Admin

#### GET /admin/categories/stats
**Description:** Get category statistics  
**Access:** Admin

### Admin Order Management

#### GET /admin/orders
**Description:** Get all orders for admin  
**Access:** Admin  
**Query Parameters:**
- `status` (string): Filter by status
- `customer_id` (integer): Filter by customer
- `date_from` (date): Filter by start date
- `date_to` (date): Filter by end date
- `per_page` (integer): Items per page
- `sort_by` (string): Sort field
- `sort_direction` (string): Sort direction

**Response (200):**
```json
{
  "orders": [
    {
      "id": 1,
      "order_number": "ORD-2024-001",
      "customer": {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com"
      },
      "total_amount": 299.99,
      "status": "pending",
      "status_label": "Pending",
      "items_count": 2,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "total": 1250,
  "totalPages": 125,
  "currentPage": 1,
  "perPage": 10
}
```

#### GET /admin/orders/{orderNumber}
**Description:** Get order details  
**Access:** Admin

#### PUT /admin/orders/{orderNumber}
**Description:** Update order  
**Access:** Admin

#### PATCH /admin/orders/{id}/status
**Description:** Update order status (React-specific)  
**Access:** Admin  
**Request Body:**
```json
{
  "status": "processing"
}
```

#### GET /admin/orders/stats
**Description:** Get order statistics  
**Access:** Admin  
**Response (200):**
```json
{
  "data": {
    "total_orders": 1250,
    "pending_orders": 25,
    "processing_orders": 45,
    "shipped_orders": 30,
    "delivered_orders": 1100,
    "cancelled_orders": 50,
    "total_revenue": 125000.00,
    "average_order_value": 100.00,
    "orders_today": 15,
    "orders_this_week": 85,
    "orders_this_month": 150
  }
}
```

#### POST /admin/orders/bulk-update
**Description:** Bulk update orders  
**Access:** Admin  
**Request Body:**
```json
{
  "order_ids": [1, 2, 3],
  "action": "update_status",
  "data": {
    "status": "processing"
  }
}
```

### Admin User Management

#### GET /admin/users
**Description:** Get all users  
**Access:** Admin  
**Query Parameters:**
- `search` (string): Search term
- `role` (string): Filter by role (user, admin)
- `status` (string): Filter by status
- `per_page` (integer): Items per page

#### GET /admin/users/{id}
**Description:** Get user details  
**Access:** Admin  
**Response (200):**
```json
{
  "data": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "role": "user",
    "is_active": true,
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z",
    "stats": {
      "total_orders": 12,
      "total_spent": 1299.88,
      "average_order_value": 108.32,
      "wishlist_count": 5,
      "reviews_count": 8
    }
  }
}
```

#### POST /admin/users
**Description:** Create new admin user  
**Access:** Admin  
**Request Body:**
```json
{
  "name": "New Admin",
  "email": "admin@example.com",
  "password": "password123",
  "password_confirmation": "password123",
  "role": "admin",
  "phone": "+1234567890"
}
```

#### PUT /admin/users/{id}
**Description:** Update user  
**Access:** Admin

#### DELETE /admin/users/{id}
**Description:** Delete user  
**Access:** Admin

#### GET /admin/users/stats
**Description:** Get user statistics  
**Access:** Admin  
**Response (200):**
```json
{
  "data": {
    "total_users": 2500,
    "active_users": 2200,
    "inactive_users": 300,
    "admin_users": 5,
    "regular_users": 2495,
    "new_users_today": 5,
    "new_users_this_week": 25,
    "new_users_this_month": 120
  }
}
```

#### GET /admin/customers
**Description:** Get customers (users with 'user' role)  
**Access:** Admin  
**Query Parameters:**
- `search` (string): Search term
- `per_page` (integer): Items per page

---

## 🔍 Error Responses

### Common Error Codes

- **400 Bad Request**: Invalid request data
- **401 Unauthorized**: Authentication required
- **403 Forbidden**: Insufficient permissions
- **404 Not Found**: Resource not found
- **422 Unprocessable Entity**: Validation errors
- **429 Too Many Requests**: Rate limit exceeded
- **500 Internal Server Error**: Server error

### Error Response Format

```json
{
  "message": "Error description",
  "errors": {
    "field_name": ["Field validation error message"]
  }
}
```

### Validation Error Example

```json
{
  "message": "Validation failed",
  "errors": {
    "email": ["The email field is required."],
    "password": ["The password must be at least 8 characters."]
  }
}
```

---

## 📋 Rate Limiting

API endpoints are rate limited to prevent abuse:

- **General API**: 60 requests per minute per IP
- **Authentication**: 5 requests per minute per IP
- **File uploads**: 10 requests per minute per user
- **Admin endpoints**: 100 requests per minute per admin user

Rate limit headers are included in responses:
- `X-RateLimit-Limit`: The rate limit ceiling
- `X-RateLimit-Remaining`: The number of requests left
- `X-RateLimit-Reset`: The time when the rate limit will reset

---

## 📊 Pagination

List endpoints support pagination with the following parameters:

- `page` (integer): Page number (default: 1)
- `per_page` (integer): Items per page (default: 15, max: 100)

Pagination metadata is included in the response:

```json
{
  "meta": {
    "current_page": 1,
    "last_page": 10,
    "per_page": 15,
    "total": 150,
    "from": 1,
    "to": 15
  }
}
```

For React-compatible endpoints, pagination format is:

```json
{
  "total": 150,
  "totalPages": 10,
  "currentPage": 1,
  "perPage": 15
}
```

---

## 🔐 Security Considerations

1. **Authentication**: Laravel Sanctum token-based authentication
2. **Authorization**: Role-based access control (RBAC)
3. **CORS**: Configured for appropriate origins
4. **Input Validation**: All inputs validated server-side
5. **Rate Limiting**: Applied to prevent abuse
6. **File Upload Security**: File types, sizes, and content validation
7. **SQL Injection Prevention**: Laravel ORM and query builder
8. **XSS Prevention**: Output properly escaped
9. **CSRF Protection**: CSRF tokens for state-changing operations
10. **Secure Headers**: Security headers implemented

---

## 📝 Testing

You can test the API using tools like:

- **Postman**: Import the endpoints and test interactively
- **cURL**: Command-line testing
- **Insomnia**: REST client for API testing
- **Swagger UI**: Interactive API documentation at `/api/documentation`

### Example cURL Requests

```bash
# Health check
curl -X GET "http://localhost:8000/api/health" \
  -H "Accept: application/json"

# Register a new user
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "password123",
    "password_confirmation": "password123"
  }'

# Get products with authentication
curl -X GET "http://localhost:8000/api/products" \
  -H "Authorization: Bearer your-token-here" \
  -H "Accept: application/json"

# Create an order
curl -X POST "http://localhost:8000/api/orders" \
  -H "Authorization: Bearer your-token-here" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": {
      "name": "John Doe",
      "address_line_1": "123 Main St",
      "city": "New York",
      "state": "NY",
      "postal_code": "10001",
      "country": "USA"
    },
    "payment_method": "credit_card"
  }'

# Admin dashboard stats
curl -X GET "http://localhost:8000/api/admin/dashboard/stats" \
  -H "Authorization: Bearer admin-token-here" \
  -H "Accept: application/json"
```

---

## 🚀 Getting Started

1. **Set up the Laravel application**
2. **Configure environment variables**
3. **Run database migrations**: `php artisan migrate`
4. **Seed initial data**: `php artisan db:seed`
5. **Generate API documentation**: `php artisan l5-swagger:generate`
6. **Start the development server**: `php artisan serve`
7. **Start testing the API endpoints**

For development, ensure you have:
- PHP 8.2+
- Laravel 12
- PostgreSQL database (SQLite for testing)
- Composer dependencies installed
- Node.js and npm for frontend assets

---

## 📖 API Documentation

- **Interactive Documentation**: Available at `/api/documentation`
- **OpenAPI Specification**: Complete OpenAPI 3.0 specification
- **Postman Collection**: Available for download
- **SDK**: PHP SDK available for integration

---

## 🔄 Versioning

- **Current Version**: v1
- **Versioning Strategy**: URL-based versioning
- **Backward Compatibility**: Maintained for major versions
- **Deprecation Policy**: 6-month notice for deprecated endpoints

---

## 📈 Monitoring and Analytics

- **API Metrics**: Request/response times, error rates
- **Health Monitoring**: Endpoint availability and performance
- **Usage Analytics**: Endpoint usage patterns and trends
- **Error Tracking**: Comprehensive error logging and tracking

---

## 🎯 Summary

This updated API documentation covers **31+ endpoints** across:

- **🏥 Health Check**: 2 endpoints
- **🔐 Authentication**: 8 endpoints
- **📦 Products**: 7 endpoints
- **🏷️ Categories**: 6 endpoints
- **🛒 Shopping Cart**: 8 endpoints
- **📋 Orders**: 8 endpoints
- **❤️ Wishlist**: 7 endpoints
- **⭐ Reviews**: 6 endpoints
- **📁 File Upload**: 3 endpoints
- **👨‍💼 Admin Management**: 25+ endpoints

The API provides a complete e-commerce platform with comprehensive React frontend integration, advanced admin management capabilities, and production-ready features including authentication, validation, error handling, and comprehensive documentation.

All endpoints are fully functional, tested, and ready for production use with proper security measures, rate limiting, and comprehensive error handling.