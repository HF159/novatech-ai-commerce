# API Integration Guide

## Base Configuration

```javascript
Base URL: {VITE_API_BASE_URL} (default: http://localhost:3000/api)
Timeout: 10 seconds
Content-Type: application/json
```

## Authentication

### Headers Required
```http
Authorization: Bearer {token}
Content-Type: application/json
```

### Token Refresh Flow
```javascript
// When 401 received, attempt refresh
POST /auth/refresh
{
  "refreshToken": "string"
}

// Response
{
  "token": "string",
  "refreshToken": "string"
}
```

## Core API Endpoints

### Authentication Endpoints

#### POST /auth/login
```javascript
// Request
{
  "email": "string",
  "password": "string"
}

// Response
{
  "token": "string",
  "refreshToken": "string",
  "user": {
    "id": "string",
    "email": "string",
    "firstName": "string",
    "lastName": "string",
    "role": "customer" | "manager" | "admin",
    "permissions": ["string"],
    "avatar": "string?",
    "isEmailVerified": boolean,
    "createdAt": "ISO8601",
    "updatedAt": "ISO8601"
  }
}
```

#### POST /auth/register
```javascript
// Request
{
  "email": "string",
  "password": "string",
  "firstName": "string",
  "lastName": "string",
  "phone": "string?",
  "dateOfBirth": "ISO8601?"
}

// Response: Same as login
```

#### GET /auth/me
```javascript
// Headers: Authorization required
// Response: User object (same structure as login)
```

#### POST /auth/logout
```javascript
// Headers: Authorization required
// Request: {} (empty body)
// Response: { "message": "Logged out successfully" }
```

### Product Endpoints

#### GET /products
```javascript
// Query Parameters
{
  "page": number (default: 1),
  "limit": number (default: 20, max: 100),
  "category": "string?",
  "search": "string?",
  "minPrice": number?,
  "maxPrice": number?,
  "sortBy": "name" | "price" | "rating" | "createdAt",
  "sortOrder": "asc" | "desc",
  "inStock": boolean?
}

// Response
{
  "products": [
    {
      "id": "string",
      "name": "string",
      "description": "string",
      "price": number,
      "originalPrice": number?,
      "images": ["string"],
      "category": {
        "id": "string",
        "name": "string",
        "slug": "string"
      },
      "brand": "string?",
      "sku": "string",
      "stock": number,
      "isActive": boolean,
      "rating": number,
      "reviewCount": number,
      "tags": ["string"],
      "specifications": {
        "key": "value"
      },
      "createdAt": "ISO8601",
      "updatedAt": "ISO8601"
    }
  ],
  "pagination": {
    "current": number,
    "total": number,
    "pages": number,
    "hasNext": boolean,
    "hasPrev": boolean
  },
  "filters": {
    "categories": [{"id": "string", "name": "string", "count": number}],
    "brands": [{"name": "string", "count": number}],
    "priceRange": {"min": number, "max": number}
  }
}
```

#### GET /products/{id}
```javascript
// Response
{
  "id": "string",
  "name": "string",
  "description": "string",
  "price": number,
  "originalPrice": number?,
  "images": ["string"],
  "category": {
    "id": "string",
    "name": "string",
    "slug": "string"
  },
  "brand": "string?",
  "sku": "string",
  "stock": number,
  "isActive": boolean,
  "rating": number,
  "reviewCount": number,
  "tags": ["string"],
  "specifications": {
    "key": "value"
  },
  "variants": [
    {
      "id": "string",
      "name": "string",
      "price": number,
      "stock": number,
      "attributes": {"size": "L", "color": "red"}
    }
  ],
  "relatedProducts": ["string"],
  "createdAt": "ISO8601",
  "updatedAt": "ISO8601"
}
```

### Cart Endpoints

#### GET /cart
```javascript
// Headers: Authorization required
// Response
{
  "id": "string",
  "items": [
    {
      "id": "string",
      "productId": "string",
      "variantId": "string?",
      "quantity": number,
      "price": number,
      "product": {
        "name": "string",
        "images": ["string"],
        "stock": number
      }
    }
  ],
  "subtotal": number,
  "tax": number,
  "total": number,
  "itemCount": number,
  "updatedAt": "ISO8601"
}
```

#### POST /cart/items
```javascript
// Headers: Authorization required
// Request
{
  "productId": "string",
  "variantId": "string?",
  "quantity": number
}

// Response: Updated cart object
```

#### PUT /cart/items/{itemId}
```javascript
// Headers: Authorization required
// Request
{
  "quantity": number
}

// Response: Updated cart object
```

#### DELETE /cart/items/{itemId}
```javascript
// Headers: Authorization required
// Response: Updated cart object
```

### Wishlist Endpoints

#### GET /wishlist
```javascript
// Headers: Authorization required
// Response
{
  "id": "string",
  "items": [
    {
      "id": "string",
      "productId": "string",
      "product": {
        "id": "string",
        "name": "string",
        "price": number,
        "images": ["string"],
        "stock": number,
        "rating": number
      },
      "addedAt": "ISO8601"
    }
  ],
  "totalItems": number
}
```

#### POST /wishlist/items
```javascript
// Headers: Authorization required
// Request
{
  "productId": "string"
}

// Response: Updated wishlist object
```

#### DELETE /wishlist/items/{productId}
```javascript
// Headers: Authorization required
// Response: Updated wishlist object
```

### Order Endpoints

#### GET /orders
```javascript
// Headers: Authorization required
// Query Parameters
{
  "page": number (default: 1),
  "limit": number (default: 10),
  "status": "pending" | "confirmed" | "shipped" | "delivered" | "cancelled"?
}

// Response
{
  "orders": [
    {
      "id": "string",
      "orderNumber": "string",
      "status": "string",
      "items": [
        {
          "productId": "string",
          "productName": "string",
          "quantity": number,
          "price": number,
          "total": number
        }
      ],
      "subtotal": number,
      "tax": number,
      "shipping": number,
      "total": number,
      "shippingAddress": {
        "street": "string",
        "city": "string",
        "state": "string",
        "zipCode": "string",
        "country": "string"
      },
      "createdAt": "ISO8601",
      "updatedAt": "ISO8601"
    }
  ],
  "pagination": {
    "current": number,
    "total": number,
    "pages": number,
    "hasNext": boolean,
    "hasPrev": boolean
  }
}
```

#### POST /orders
```javascript
// Headers: Authorization required
// Request
{
  "items": [
    {
      "productId": "string",
      "variantId": "string?",
      "quantity": number
    }
  ],
  "shippingAddress": {
    "street": "string",
    "city": "string",
    "state": "string",
    "zipCode": "string",
    "country": "string"
  },
  "paymentMethod": {
    "type": "credit_card" | "paypal" | "stripe",
    "token": "string"
  }
}

// Response: Order object
```

### Review Endpoints

#### GET /products/{productId}/reviews
```javascript
// Query Parameters
{
  "page": number (default: 1),
  "limit": number (default: 10),
  "sortBy": "rating" | "date",
  "sortOrder": "asc" | "desc"
}

// Response
{
  "reviews": [
    {
      "id": "string",
      "userId": "string",
      "userName": "string",
      "rating": number,
      "title": "string",
      "comment": "string",
      "verified": boolean,
      "helpful": number,
      "createdAt": "ISO8601"
    }
  ],
  "summary": {
    "averageRating": number,
    "totalReviews": number,
    "ratingDistribution": {
      "5": number,
      "4": number,
      "3": number,
      "2": number,
      "1": number
    }
  },
  "pagination": {
    "current": number,
    "total": number,
    "pages": number
  }
}
```

#### POST /products/{productId}/reviews
```javascript
// Headers: Authorization required
// Request
{
  "rating": number (1-5),
  "title": "string",
  "comment": "string"
}

// Response: Review object
```

## Admin Endpoints

### Dashboard Analytics

#### GET /admin/analytics/dashboard
```javascript
// Headers: Authorization required (admin/manager role)
// Response
{
  "salesMetrics": {
    "totalRevenue": number,
    "totalOrders": number,
    "averageOrderValue": number,
    "conversionRate": number,
    "period": "string",
    "previousPeriod": {
      "totalRevenue": number,
      "totalOrders": number,
      "averageOrderValue": number,
      "conversionRate": number
    }
  },
  "topProducts": [
    {
      "productId": "string",
      "name": "string",
      "sales": number,
      "revenue": number
    }
  ],
  "recentOrders": [
    {
      "id": "string",
      "orderNumber": "string",
      "customerName": "string",
      "total": number,
      "status": "string",
      "createdAt": "ISO8601"
    }
  ],
  "stockAlerts": [
    {
      "productId": "string",
      "name": "string",
      "currentStock": number,
      "minThreshold": number
    }
  ]
}
```

### Product Management

#### POST /admin/products
```javascript
// Headers: Authorization required (admin/manager role)
// Content-Type: multipart/form-data for image uploads
// Request
{
  "name": "string",
  "description": "string",
  "price": number,
  "originalPrice": number?,
  "categoryId": "string",
  "brand": "string?",
  "sku": "string",
  "stock": number,
  "tags": ["string"],
  "specifications": {"key": "value"},
  "images": [File]
}

// Response: Product object
```

#### PUT /admin/products/{id}
```javascript
// Headers: Authorization required (admin/manager role)
// Request: Same as POST
// Response: Updated product object
```

#### DELETE /admin/products/{id}
```javascript
// Headers: Authorization required (admin role)
// Response: { "message": "Product deleted successfully" }
```

## Error Response Format

All endpoints should return errors in this standardized format:

```javascript
// HTTP Status Codes: 400, 401, 403, 404, 409, 422, 500
{
  "error": {
    "code": "string", // Machine-readable error code
    "message": "string", // Human-readable error message
    "details": "string?", // Additional error context
    "field": "string?", // Field name for validation errors
    "timestamp": "ISO8601",
    "path": "string" // API endpoint path
  }
}
```

### Common Error Codes

| Code | Status | Description |
|------|--------|-------------|
| `INVALID_CREDENTIALS` | 401 | Login failed |
| `TOKEN_EXPIRED` | 401 | Access token expired |
| `TOKEN_INVALID` | 401 | Malformed or invalid token |
| `INSUFFICIENT_PERMISSIONS` | 403 | User lacks required permissions |
| `RESOURCE_NOT_FOUND` | 404 | Requested resource doesn't exist |
| `VALIDATION_ERROR` | 422 | Request data validation failed |
| `DUPLICATE_RESOURCE` | 409 | Resource already exists |
| `STOCK_INSUFFICIENT` | 409 | Not enough inventory |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Server error |

## Real-time Features

### WebSocket Connection
```javascript
// Connect to WebSocket
ws://localhost:3000/ws?token={jwt_token}

// Stock updates
{
  "type": "STOCK_UPDATE",
  "data": {
    "productId": "string",
    "stock": number,
    "isLowStock": boolean
  }
}

// Order status updates
{
  "type": "ORDER_STATUS",
  "data": {
    "orderId": "string",
    "status": "string",
    "userId": "string"
  }
}
```

## File Upload Requirements

### Product Images
- Endpoint: `POST /admin/products/{id}/images`
- Max file size: 5MB per image
- Supported formats: JPEG, PNG, WebP
- Max images per product: 10
- Image processing: Auto-resize to multiple sizes (thumbnail, medium, large)

### User Avatars
- Endpoint: `POST /users/avatar`
- Max file size: 2MB
- Supported formats: JPEG, PNG
- Image processing: Auto-resize to 200x200px

## Rate Limiting

| Endpoint Pattern | Limit | Window |
|------------------|--------|---------|
| `/auth/login` | 5 requests | 15 minutes |
| `/auth/register` | 3 requests | 1 hour |
| `/products` | 100 requests | 1 minute |
| `/cart/*` | 50 requests | 1 minute |
| `/admin/*` | 200 requests | 1 minute |

## Data Validation Rules

### User Registration
- Email: Valid format, unique
- Password: Min 8 characters, must include uppercase, lowercase, number
- Phone: Valid format (optional)

### Product Management
- Name: 3-200 characters
- Price: Positive number, max 2 decimal places
- SKU: Unique, alphanumeric, 6-20 characters
- Stock: Non-negative integer

### Order Processing
- Quantity: Positive integer
- Address: All fields required except apartment/unit
- Payment: Valid payment method token required