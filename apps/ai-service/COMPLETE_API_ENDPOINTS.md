# 📋 Complete API Endpoints Reference

## 🌐 Base Configuration
- **Base URL**: `http://192.168.10.104:8003` (Your server)
- **API Prefix**: `/api/v1/business-ai`
- **Authentication**: Bearer token or Email-based

---

## 🔥 **PRIMARY CONVERSATION ENDPOINTS**

### 1. **Create New Conversation**
```http
POST /api/v1/business-ai/conversations/create
Content-Type: application/json

{
  "email": "admin@admin.com",
  "initial_message": "Hello, I need help with my business analytics",
  "conversation_type": "general"
}
```

**Response:**
```json
{
  "success": true,
  "conversation_id": "conv_admin_user_1234567890",
  "email": "admin@admin.com",
  "conversation_type": "general",
  "message_count": 2,
  "created_at": "2024-01-13T10:30:00",
  "initial_message_added": true,
  "ai_response": {
    "content": "Hello! I'm here to help you analyze your business performance...",
    "message_id": "resp_1234567890_001",
    "processing_time": 1.2,
    "tokens_used": 145,
    "user_intent": "business_analytics_request",
    "function_calls": [],
    "timestamp": "2024-01-13T10:30:01"
  }
}
```

### 2. **Continue Existing Conversation**
```http
POST /api/v1/business-ai/conversations/continue
Content-Type: application/json

{
  "conversation_id": "conv_admin_user_1234567890",
  "message": "Show me my sales data for this month",
  "email": "admin@admin.com"
}
```

**Response:**
```json
{
  "success": true,
  "conversation_id": "conv_admin_user_1234567890",
  "user_message_added": {
    "role": "user",
    "content": "Show me my sales data for this month",
    "timestamp": "2024-01-13T10:32:00",
    "message_id": "msg_1234567890_003",
    "user_email": "admin@admin.com"
  },
  "ai_response": {
    "content": "Based on your sales data...",
    "message_id": "resp_1234567890_002",
    "processing_time": 2.8,
    "tokens_used": 285,
    "user_intent": "sales_data_analysis",
    "function_calls": [],
    "timestamp": "2024-01-13T10:32:03"
  },
  "total_messages": 4,
  "updated_at": "2024-01-13T10:32:03",
  "conversation_status": "active"
}
```

### 3. **Get Conversation History**
```http
GET /api/v1/business-ai/conversations/{conversation_id}/history
```

**Example:**
```http
GET /api/v1/business-ai/conversations/conv_admin_user_1234567890/history
```

**Response:**
```json
{
  "success": true,
  "conversation_id": "conv_admin_user_1234567890",
  "message_count": 4,
  "messages": [
    {
      "role": "user",
      "content": "Hello, I need help with my business analytics",
      "timestamp": "2024-01-13T10:30:00",
      "message_id": "msg_1234567890_001"
    },
    {
      "role": "assistant",
      "content": "Hello! I'm here to help you analyze your business performance...",
      "timestamp": "2024-01-13T10:30:01",
      "message_id": "resp_1234567890_001"
    }
  ],
  "created_at": "2024-01-13T10:30:00",
  "updated_at": "2024-01-13T10:32:03"
}
```

### 4. **Get All User Conversations**
```http
GET /api/v1/business-ai/conversations/user/{email}
```

**Example:**
```http
GET /api/v1/business-ai/conversations/user/admin@admin.com
```

**Response:**
```json
{
  "success": true,
  "email": "admin@admin.com",
  "conversation_count": 3,
  "conversations": [
    {
      "conversation_id": "conv_admin_user_1234567890",
      "message_count": 4,
      "created_at": "2024-01-13T10:30:00",
      "updated_at": "2024-01-13T10:32:03",
      "preview": "Hello, I need help with my business analytics",
      "last_activity": "2024-01-13T10:32:03"
    }
  ],
  "retrieved_at": "2024-01-13T10:35:00"
}
```

### 5. **Delete Conversation**
```http
DELETE /api/v1/business-ai/conversations/{conversation_id}?email={email}
```

**Example:**
```http
DELETE /api/v1/business-ai/conversations/conv_admin_user_1234567890?email=admin@admin.com
```

**Response:**
```json
{
  "success": true,
  "message": "Conversation deleted successfully",
  "conversation_id": "conv_admin_user_1234567890",
  "email": "admin@admin.com",
  "deleted_at": "2024-01-13T10:36:00"
}
```

---

## 🎯 **LEGACY/ALTERNATIVE ENDPOINTS**

### 6. **Text Query (What you're currently using)**
```http
POST /api/v1/business-ai/text-query
Authorization: Bearer YOUR_TOKEN
Content-Type: application/json

{
  "message": "Show me my business analytics",
  "conversation_id": "conv_admin_user_1234567890"  // Optional - for continuing conversation
}
```

**Response:**
```json
{
  "success": true,
  "response": "Here's your business analytics...",
  "processing_time": 1.998,
  "function_calls": [],
  "voice_enabled": false,
  "message_id": "msg_1234567890_001",
  "conversation_id": "conv_admin_user_1234567890",
  "timestamp": "2024-01-13T10:30:01",
  "user_intent": "business_analytics",
  "tokens_used": 150
}
```

### 7. **Voice Query**
```http
POST /api/v1/business-ai/voice-query
Content-Type: application/json

{
  "message": "Show me my sales data",
  "conversation_id": "conv_admin_user_1234567890",
  "voice_enabled": true,
  "voice_id": "21m00Tcm4TlvDq8ikWAM"
}
```

**Response:**
```json
{
  "success": true,
  "response": "Here's your sales data...",
  "voice_response": "base64_encoded_audio_data",
  "voice_error": null,
  "processing_time": 2.5,
  "user_intent": "sales_data",
  "function_calls": [],
  "quota_info": {},
  "voice_enabled": true
}
```

---

## 🔧 **UTILITY ENDPOINTS**

### 8. **Get AI Capabilities**
```http
GET /api/v1/business-ai/capabilities
```

**Response:**
```json
{
  "business_ai_capabilities": {
    "analytics": [
      "Sales trends and revenue analysis",
      "Inventory management and stock levels",
      "Customer segmentation and behavior"
    ],
    "forecasting": [
      "Sales forecasting and projections",
      "Customer growth predictions"
    ],
    "recommendations": [
      "Inventory reorder suggestions",
      "Marketing strategy recommendations"
    ],
    "voice_queries": [
      "What are my sales this month?",
      "Which products need restocking?"
    ]
  }
}
```

### 9. **Get Voice Quota**
```http
GET /api/v1/business-ai/voice-quota
```

**Response:**
```json
{
  "quota": {
    "characters_used": 1250,
    "characters_remaining": 8750,
    "minutes_used": 5.2,
    "minutes_remaining": 14.8
  },
  "tier_limits": {
    "starter": {
      "characters_per_month": 10000,
      "minutes_per_month": 20
    }
  },
  "upgrade_needed": false
}
```

### 10. **Get Available Voices**
```http
GET /api/v1/business-ai/available-voices
```

**Response:**
```json
{
  "voices": [
    {
      "voice_id": "21m00Tcm4TlvDq8ikWAM",
      "name": "Rachel",
      "gender": "female",
      "accent": "american"
    }
  ],
  "default_voice_id": "21m00Tcm4TlvDq8ikWAM",
  "recommended_for_business": [
    {
      "voice_id": "21m00Tcm4TlvDq8ikWAM",
      "name": "Rachel",
      "description": "Professional, clear American female voice - ideal for business reports"
    }
  ]
}
```

### 11. **Upgrade Voice Plan**
```http
POST /api/v1/business-ai/upgrade-voice-plan
Content-Type: application/json

{
  "tier": "pro"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Successfully upgraded to pro plan",
  "new_quota": {
    "characters_per_month": 100000,
    "minutes_per_month": 200
  },
  "tier_benefits": {
    "characters_per_month": 100000,
    "minutes_per_month": 200
  }
}
```

### 12. **Health Check**
```http
GET /api/v1/business-ai/health
```

**Response:**
```json
{
  "status": "healthy",
  "business_ai_service": "operational",
  "voice_service": "operational",
  "analytics_access": "available",
  "ai_response_time": 1.5,
  "elevenlabs_api": "configured",
  "voice_features": "available"
}
```

---

## 📊 **ADVANCED ANALYTICS ENDPOINTS**

### 13. **Real-time Dashboard**
```http
GET /api/v1/business-ai/dashboard/realtime
```

**Response:**
```json
{
  "success": true,
  "dashboard": {
    "sales_overview": {
      "total_sales": 125000,
      "total_orders": 450,
      "average_order_value": 277.78
    },
    "inventory_alerts": [
      {
        "product": "iPhone 15",
        "stock_level": 5,
        "reorder_point": 10
      }
    ],
    "customer_metrics": {
      "active_customers": 1250,
      "new_customers": 45
    }
  },
  "generated_at": "2024-01-13T10:30:00"
}
```

### 14. **Sales Forecast**
```http
GET /api/v1/business-ai/analytics/sales-forecast?days_ahead=30&include_seasonality=true
```

**Response:**
```json
{
  "success": true,
  "forecast": {
    "predicted_sales": 145000,
    "confidence_interval": {
      "low": 130000,
      "high": 160000
    },
    "seasonal_factors": {
      "trend": "increasing",
      "seasonal_boost": 0.15
    }
  }
}
```

### 15. **Customer Churn Analysis**
```http
GET /api/v1/business-ai/analytics/customer-churn?customer_id=123
```

**Response:**
```json
{
  "success": true,
  "churn_analysis": {
    "churn_probability": 0.23,
    "risk_factors": [
      "Decreased purchase frequency",
      "Lower engagement with emails"
    ],
    "retention_recommendations": [
      "Send personalized discount",
      "Reach out with customer survey"
    ]
  }
}
```

### 16. **Inventory Predictions**
```http
GET /api/v1/business-ai/analytics/inventory-prediction?product_id=456
```

**Response:**
```json
{
  "success": true,
  "inventory_predictions": {
    "demand_forecast": {
      "next_7_days": 25,
      "next_30_days": 120
    },
    "reorder_recommendations": {
      "reorder_quantity": 100,
      "reorder_date": "2024-01-20",
      "urgency": "medium"
    }
  }
}
```

### 17. **Seasonal Trends**
```http
GET /api/v1/business-ai/analytics/seasonal-trends?category=electronics
```

**Response:**
```json
{
  "success": true,
  "seasonal_trends": {
    "current_season": "winter",
    "seasonal_boost": 0.25,
    "peak_months": ["November", "December"],
    "recommendations": [
      "Increase electronics inventory for holiday season",
      "Prepare marketing campaigns for Black Friday"
    ]
  }
}
```

### 18. **Comprehensive Insights**
```http
POST /api/v1/business-ai/insights/comprehensive
Content-Type: application/json

{
  "query_type": "dashboard",
  "parameters": {
    "days_ahead": 30,
    "include_seasonality": true
  },
  "include_recommendations": true
}
```

**Response:**
```json
{
  "success": true,
  "query_type": "dashboard",
  "insights": {
    "executive_summary": "Your business is performing well with 12% growth...",
    "key_metrics": {},
    "recommendations": [
      "Focus on mobile optimization",
      "Expand electronics inventory"
    ]
  },
  "include_recommendations": true
}
```

---

## 🎯 **RECOMMENDED USAGE PATTERNS**

### **For New Conversations:**
1. Use `POST /conversations/create` with initial message
2. Get AI response immediately
3. Continue with `POST /conversations/continue`

### **For Existing Conversations:**
1. Use `POST /conversations/continue` with conversation_id
2. Or use `POST /text-query` with conversation_id (your current method)

### **For Conversation Management:**
1. List all conversations: `GET /conversations/user/{email}`
2. Get history: `GET /conversations/{id}/history`
3. Delete: `DELETE /conversations/{id}?email={email}`

### **For Voice Features:**
1. Use `POST /voice-query` for voice-enabled responses
2. Check quota: `GET /voice-quota`
3. Get available voices: `GET /available-voices`

---

## 🔥 **YOUR CURRENT SETUP**

Based on your logs, you're using:
- **Endpoint**: `POST /api/v1/business-ai/text-query`
- **Server**: `http://192.168.10.104:8003`
- **Authentication**: Bearer token
- **Conversation ID**: `conv_admin_user_1752770414`

**This is working perfectly! Your conversations are being saved and you can continue them by including the conversation_id in your requests.**