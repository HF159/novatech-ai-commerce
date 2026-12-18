# Flutter App API Documentation

## Overview

This document provides comprehensive API documentation for integrating Flutter mobile applications with the AI Ecommerce FastAPI service. The API is designed for business intelligence mobile apps with voice assistant capabilities.

**Base URL**: `http://your-domain:8001`
**API Version**: v1
**Content-Type**: `application/json`

## Table of Contents

1. [Authentication & Authorization](#authentication--authorization)
2. [Business Chat & Sessions](#business-chat--sessions)
3. [Real-Time Voice API](#real-time-voice-api)
4. [Business Intelligence](#business-intelligence)
5. [Order Management](#order-management)
6. [Notifications](#notifications)
7. [Email Campaigns](#email-campaigns)
8. [WebSocket Connections](#websocket-connections)
9. [Error Handling](#error-handling)
10. [Flutter Integration Examples](#flutter-integration-examples)

---

## Authentication & Authorization

### Laravel Sanctum Token Authentication

The API uses Laravel Sanctum tokens for authentication. Tokens must be included in the `Authorization` header.

**Header Format**:
```
Authorization: Bearer {token_id}|{plaintext_token}
```

### Authentication Endpoints

#### Verify Token
```http
POST /api/v1/auth/verify
Authorization: Bearer {token}
```

**Response**:
```json
{
  "valid": true,
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "role": "admin"
  },
  "expires_at": "2024-12-31T23:59:59Z"
}
```

#### Test Authentication
```http
GET /test/sanctum/verify
Authorization: Bearer {token}
```

**Response**:
```json
{
  "status": "success",
  "message": "Sanctum token validated successfully",
  "user_data": {
    "user_id": "uuid",
    "email": "user@example.com", 
    "role": "admin",
    "laravel_user_id": "123"
  }
}
```

---

## Business Chat & Sessions

### Chat Session Management

#### Create Chat Session
```http
POST /api/v1/flutter-business/chat/sessions
Authorization: Bearer {token}
Content-Type: application/json
```

**Request Body**:
```json
{
  "session_name": "Sales Analysis Session",
  "business_focus": "sales_analysis",
  "enable_voice": true,
  "timeout_minutes": 15
}
```

**Response**:
```json
{
  "session_id": "uuid",
  "owner_id": "uuid",
  "session_name": "Sales Analysis Session",
  "business_focus": "sales_analysis",
  "enable_voice": true,
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z",
  "expires_at": "2024-01-15T10:45:00Z",
  "timeout_minutes": 15
}
```

#### Get All Chat Sessions
```http
GET /api/v1/flutter-business/chat/sessions?include_expired=false
Authorization: Bearer {token}
```

**Response**:
```json
[
  {
    "session_id": "uuid",
    "session_name": "Sales Analysis Session",
    "business_focus": "sales_analysis",
    "is_active": true,
    "created_at": "2024-01-15T10:30:00Z",
    "message_count": 12
  }
]
```

#### Get Specific Chat Session
```http
GET /api/v1/flutter-business/chat/sessions/{session_id}
Authorization: Bearer {token}
```

**Response**:
```json
{
  "session": {
    "session_id": "uuid",
    "session_name": "Sales Analysis Session",
    "is_active": true,
    "created_at": "2024-01-15T10:30:00Z"
  },
  "message_count": 12,
  "recent_messages": [
    {
      "message_id": "uuid",
      "role": "user",
      "content": "What are today's sales numbers?",
      "timestamp": "2024-01-15T10:35:00Z"
    },
    {
      "message_id": "uuid", 
      "role": "assistant",
      "content": "Today's sales total $4,250 across 23 orders...",
      "timestamp": "2024-01-15T10:35:15Z"
    }
  ]
}
```

#### Send Message
```http
POST /api/v1/flutter-business/chat/sessions/{session_id}/messages
Authorization: Bearer {token}
Content-Type: application/json
```

**Request Body**:
```json
{
  "message": "What are this week's top-selling products?",
  "enable_voice_response": true,
  "voice_preference": "alloy"
}
```

**Response**:
```json
{
  "message": {
    "message_id": "uuid",
    "role": "user", 
    "content": "What are this week's top-selling products?",
    "timestamp": "2024-01-15T10:40:00Z"
  },
  "ai_response": {
    "message_id": "uuid",
    "role": "assistant",
    "content": "This week's top-selling products are...",
    "timestamp": "2024-01-15T10:40:15Z",
    "has_voice_response": true,
    "voice_response_url": "/api/v1/voice/audio/{audio_id}"
  },
  "session_updated": true,
  "quota_info": {
    "voice_characters_used": 245,
    "voice_characters_remaining": 9755,
    "voice_minutes_used": 2.5,
    "voice_minutes_remaining": 7.5
  }
}
```

#### Get Session Messages
```http
GET /api/v1/flutter-business/chat/sessions/{session_id}/messages?limit=50
Authorization: Bearer {token}
```

**Response**:
```json
[
  {
    "message_id": "uuid",
    "role": "user",
    "content": "Show me today's revenue",
    "timestamp": "2024-01-15T10:30:00Z"
  },
  {
    "message_id": "uuid",
    "role": "assistant", 
    "content": "Today's revenue is $4,250 from 23 orders...",
    "timestamp": "2024-01-15T10:30:15Z",
    "functions_used": ["get_orders_summary", "calculate_revenue"]
  }
]
```

#### Archive Chat Session
```http
DELETE /api/v1/flutter-business/chat/sessions/{session_id}
Authorization: Bearer {token}
```

**Response**:
```json
{
  "success": true,
  "message": "Session archived successfully"
}
```

---

## Real-Time Voice API

### Voice Capabilities

#### Get Voice Service Capabilities
```http
GET /api/v1/realtime-voice/capabilities
```

**Response**:
```json
{
  "real_time_streaming": true,
  "voice_activity_detection": false,
  "interrupt_handling": true,
  "multiple_voices": true,
  "business_intelligence": true,
  "openai_realtime": true,
  "elevenlabs_streaming": false,
  "max_concurrent_sessions": 100,
  "supported_audio_formats": ["pcm16", "wav", "mp3", "webm", "ogg"]
}
```

### Voice Session Management

#### Get Active Voice Sessions
```http
GET /api/v1/realtime-voice/sessions
Authorization: Bearer {token}
```

**Response**:
```json
[
  {
    "session_id": "uuid",
    "user_id": "uuid",
    "state": "active",
    "voice_preference": "alloy",
    "created_at": "2024-01-15T10:30:00Z",
    "last_activity": "2024-01-15T10:35:00Z",
    "total_audio_received": 245760,
    "total_responses_sent": 12,
    "average_latency": 1.25
  }
]
```

#### Get Voice Session Info
```http
GET /api/v1/realtime-voice/sessions/{session_id}
Authorization: Bearer {token}
```

**Response**:
```json
{
  "session_id": "uuid",
  "user_id": "uuid",
  "state": "active",
  "voice_preference": "alloy",
  "created_at": "2024-01-15T10:30:00Z",
  "last_activity": "2024-01-15T10:35:00Z",
  "total_audio_received": 245760,
  "total_responses_sent": 12,
  "average_latency": 1.25
}
```

#### Interrupt Voice Session
```http
POST /api/v1/realtime-voice/sessions/{session_id}/interrupt
Authorization: Bearer {token}
```

**Response**:
```json
{
  "success": true,
  "message": "Session interrupted successfully",
  "session_id": "uuid",
  "new_state": "interrupted"
}
```

#### Change Voice Preference
```http
POST /api/v1/realtime-voice/sessions/{session_id}/change-voice?voice=nova
Authorization: Bearer {token}
```

**Response**:
```json
{
  "success": true,
  "message": "Voice changed successfully",
  "session_id": "uuid",
  "old_voice": "alloy",
  "new_voice": "nova"
}
```

#### Terminate Voice Session
```http
DELETE /api/v1/realtime-voice/sessions/{session_id}
Authorization: Bearer {token}
```

**Response**:
```json
{
  "success": true,
  "message": "Session terminated successfully",
  "session_id": "uuid"
}
```

### Voice Service Status

#### Get Voice Service Status
```http
GET /api/v1/realtime-voice/status
```

**Response**:
```json
{
  "service_status": "operational",
  "active_sessions": 15,
  "max_sessions": 100,
  "utilization_percent": 15.0,
  "total_audio_processed_bytes": 1048576,
  "total_responses_sent": 456,
  "session_states": {
    "active": 12,
    "idle": 2,
    "processing": 1
  },
  "uptime_seconds": 86400,
  "last_updated": "2024-01-15T10:40:00Z"
}
```

#### Get Available Voices
```http
GET /api/v1/realtime-voice/voices
```

**Response**:
```json
{
  "openai_voices": [
    {
      "id": "alloy",
      "name": "Alloy",
      "description": "Neutral, professional voice",
      "gender": "neutral",
      "recommended_for": ["business", "professional"]
    },
    {
      "id": "nova",
      "name": "Nova", 
      "description": "Energetic, dynamic voice",
      "gender": "feminine",
      "recommended_for": ["marketing", "energetic"]
    }
  ],
  "elevenlabs_available": false,
  "elevenlabs_voices": []
}
```

---

## Business Intelligence

### Business Settings

#### Get Business Settings
```http
GET /api/v1/flutter-business/settings
Authorization: Bearer {token}
```

**Response**:
```json
{
  "owner_id": "uuid",
  "business_name": "My Ecommerce Store",
  "business_description": "AI-powered online retail",
  "industry": "retail",
  "business_hours": {
    "monday": {"open": "09:00", "close": "18:00"},
    "tuesday": {"open": "09:00", "close": "18:00"},
    "closed_days": ["sunday"]
  },
  "ai_preferences": {
    "default_voice": "alloy",
    "enable_voice_responses": true,
    "max_response_length": 500
  },
  "notification_preferences": {
    "enable_push_notifications": true,
    "enable_email_alerts": true,
    "alert_thresholds": {
      "low_inventory": 10,
      "high_value_order": 1000
    }
  }
}
```

#### Update Business Settings
```http
PUT /api/v1/flutter-business/settings
Authorization: Bearer {token}
Content-Type: application/json
```

**Request Body**:
```json
{
  "business_name": "Updated Store Name",
  "ai_preferences": {
    "default_voice": "nova",
    "enable_voice_responses": true
  },
  "notification_preferences": {
    "enable_push_notifications": true,
    "alert_thresholds": {
      "low_inventory": 5
    }
  }
}
```

**Response**: Same as GET response with updated values.

#### Get Business Memory Profile
```http
GET /api/v1/flutter-business/memory
Authorization: Bearer {token}
```

**Response**:
```json
{
  "owner_id": "uuid",
  "business_context": {
    "primary_products": ["electronics", "accessories"],
    "key_suppliers": ["Supplier A", "Supplier B"],
    "seasonal_patterns": {"peak_months": ["November", "December"]},
    "customer_demographics": {"primary_age_group": "25-45"}
  },
  "ai_learning": {
    "conversation_patterns": ["prefers_detailed_analytics", "voice_preferred"],
    "frequently_asked_topics": ["inventory", "sales", "customers"],
    "preferred_data_formats": ["charts", "summaries"]
  },
  "created_at": "2024-01-01T00:00:00Z",
  "last_updated": "2024-01-15T10:00:00Z"
}
```

---

## Order Management

### Order Analytics

#### Get Orders Summary
```http
GET /api/v1/flutter-business/orders/summary
Authorization: Bearer {token}
```

**Response**:
```json
{
  "total_orders": 1543,
  "pending_orders": 23,
  "completed_orders": 1475,
  "today_orders": 15,
  "revenue_today": 2450.75,
  "top_products": [
    {
      "product_id": "123",
      "name": "Wireless Headphones",
      "orders_count": 45,
      "revenue": 4500.00
    },
    {
      "product_id": "124", 
      "name": "Smartphone Case",
      "orders_count": 38,
      "revenue": 1140.00
    }
  ]
}
```

#### Get Recent Orders
```http
GET /api/v1/flutter-business/orders/recent?limit=20
Authorization: Bearer {token}
```

**Response**:
```json
{
  "orders": [
    {
      "order_id": "ORD-001",
      "customer_name": "John Doe",
      "customer_email": "john@example.com",
      "total_amount": 89.99,
      "status": "completed",
      "items_count": 3,
      "created_at": "2024-01-15T09:30:00Z",
      "items": [
        {
          "product_name": "Wireless Mouse",
          "quantity": 1,
          "price": 29.99
        }
      ]
    }
  ]
}
```

### Flutter Dashboard

#### Get Dashboard Overview
```http
GET /api/v1/flutter/dashboard/overview
Authorization: Bearer {token}
```

**Response**:
```json
{
  "revenue": {
    "today": 2450.75,
    "this_week": 15680.25,
    "this_month": 45230.80,
    "growth_percentage": 12.5
  },
  "orders": {
    "today": 15,
    "pending": 23,
    "processing": 8,
    "completed_today": 12
  },
  "customers": {
    "total": 2847,
    "new_today": 5,
    "active_sessions": 12
  },
  "top_products": [
    {
      "name": "Wireless Headphones",
      "sales_count": 45,
      "revenue": 4500.00
    }
  ],
  "recent_activities": [
    {
      "type": "new_order",
      "description": "Order #ORD-001 placed by John Doe",
      "timestamp": "2024-01-15T10:35:00Z"
    }
  ]
}
```

#### Get Revenue Analytics
```http
GET /api/v1/flutter/dashboard/revenue-analytics?period=7d
Authorization: Bearer {token}
```

**Response**:
```json
{
  "period": "7d",
  "total_revenue": 15680.25,
  "average_daily": 2240.04,
  "growth_percentage": 8.3,
  "daily_breakdown": [
    {
      "date": "2024-01-15",
      "revenue": 2450.75,
      "orders": 15
    },
    {
      "date": "2024-01-14",
      "revenue": 2180.50,
      "orders": 12
    }
  ],
  "top_performing_days": [
    {
      "date": "2024-01-15",
      "revenue": 2450.75,
      "reason": "Flash sale event"
    }
  ]
}
```

---

## Notifications

### Notification Management

#### Get Notifications
```http
GET /api/v1/flutter-business/notifications?unread_only=false
Authorization: Bearer {token}
```

**Response**:
```json
[
  {
    "notification_id": "uuid",
    "owner_id": "uuid",
    "notification_type": "order_alert",
    "title": "High Value Order Received",
    "message": "Order #ORD-001 for $1,250 requires attention",
    "priority": "high",
    "is_read": false,
    "action_required": true,
    "action_type": "review_order",
    "action_data": {
      "order_id": "ORD-001",
      "url": "/orders/ORD-001"
    },
    "send_push": true,
    "created_at": "2024-01-15T10:30:00Z",
    "read_at": null
  }
]
```

#### Create Notification
```http
POST /api/v1/flutter-business/notifications
Authorization: Bearer {token}
Content-Type: application/json
```

**Request Body**:
```json
{
  "notification_type": "inventory_alert",
  "title": "Low Inventory Warning",
  "message": "Wireless Headphones stock is running low (5 units remaining)",
  "priority": "medium",
  "action_required": true,
  "action_type": "restock_product",
  "action_data": {
    "product_id": "123",
    "current_stock": 5,
    "recommended_reorder": 50
  },
  "send_push": true
}
```

**Response**:
```json
{
  "notification_id": "uuid",
  "owner_id": "uuid",
  "notification_type": "inventory_alert",
  "title": "Low Inventory Warning",
  "message": "Wireless Headphones stock is running low (5 units remaining)",
  "priority": "medium",
  "is_read": false,
  "action_required": true,
  "action_type": "restock_product",
  "send_push": true,
  "created_at": "2024-01-15T10:35:00Z"
}
```

#### Mark Notification as Read
```http
PUT /api/v1/flutter-business/notifications/{notification_id}/read
Authorization: Bearer {token}
```

**Response**:
```json
{
  "success": true,
  "message": "Notification marked as read"
}
```

---

## Email Campaigns

### Campaign Management

#### Create Email Campaign
```http
POST /api/v1/flutter-business/email-campaigns
Authorization: Bearer {token}
Content-Type: application/json
```

**Request Body**:
```json
{
  "campaign_name": "Winter Sale 2024",
  "campaign_type": "promotional",
  "target_audience": "active_customers",
  "custom_message": "Promote our winter collection with special discounts",
  "discount_percentage": 20,
  "schedule_for": "2024-01-20T10:00:00Z"
}
```

**Response**:
```json
{
  "campaign_id": "uuid",
  "owner_id": "uuid",
  "campaign_name": "Winter Sale 2024",
  "campaign_type": "promotional",
  "target_audience": "active_customers",
  "subject_line": "🌟 Exclusive Winter Sale - 20% Off Everything!",
  "email_content": "Dear valued customer, we're excited to announce our Winter Sale...",
  "discount_percentage": 20,
  "scheduled_for": "2024-01-20T10:00:00Z",
  "status": "scheduled",
  "created_at": "2024-01-15T10:40:00Z",
  "estimated_recipients": 1250
}
```

#### Get Email Campaigns
```http
GET /api/v1/flutter-business/email-campaigns
Authorization: Bearer {token}
```

**Response**:
```json
{
  "campaigns": [
    {
      "campaign_id": "uuid",
      "campaign_name": "Winter Sale 2024",
      "campaign_type": "promotional",
      "status": "scheduled",
      "scheduled_for": "2024-01-20T10:00:00Z",
      "created_at": "2024-01-15T10:40:00Z",
      "estimated_recipients": 1250,
      "open_rate": null,
      "click_rate": null
    }
  ]
}
```

### AI-Powered Customer Outreach

#### Analyze Customers for Outreach
```http
POST /api/v1/flutter-business/ai-outreach/analyze-customers
Authorization: Bearer {token}
```

**Response**:
```json
{
  "analysis": {
    "total_customers_analyzed": 2847,
    "segments_identified": 5,
    "outreach_opportunities": 348
  },
  "recommended_actions": [
    {
      "action_type": "reactivation_campaign",
      "target_count": 125,
      "description": "Target inactive customers from last 60 days",
      "expected_conversion": "8-12%"
    },
    {
      "action_type": "upsell_campaign", 
      "target_count": 89,
      "description": "Target customers who bought basic products",
      "expected_conversion": "15-20%"
    }
  ],
  "high_value_customers": [
    {
      "customer_id": "456",
      "name": "Sarah Johnson",
      "lifetime_value": 2450.00,
      "last_purchase": "2024-01-10T00:00:00Z",
      "recommended_action": "VIP treatment program"
    }
  ],
  "at_risk_customers": [
    {
      "customer_id": "789",
      "name": "Mike Wilson", 
      "last_purchase": "2023-11-15T00:00:00Z",
      "risk_score": 0.85,
      "recommended_action": "Win-back campaign with 15% discount"
    }
  ]
}
```

#### Send Personalized Emails
```http
POST /api/v1/flutter-business/ai-outreach/send-personalized-emails
Authorization: Bearer {token}
Content-Type: application/json
```

**Request Body**:
```json
{
  "customer_ids": ["456", "789", "101"],
  "message_type": "reactivation"
}
```

**Response**:
```json
{
  "success": true,
  "message": "Personalized emails queued for 3 customers",
  "estimated_delivery": "5-10 minutes"
}
```

---

## WebSocket Connections

### Real-Time Chat WebSocket

#### Connect to Chat WebSocket
```
ws://your-domain:8001/ws/chat/{user_id}?token={auth_token}
```

**Connection Message**:
```json
{
  "type": "connection_established",
  "user_id": "uuid",
  "session_id": "uuid",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Send Message**:
```json
{
  "type": "chat_message",
  "content": "What are today's sales numbers?",
  "session_id": "uuid"
}
```

**Receive AI Response**:
```json
{
  "type": "ai_response",
  "content": "Today's sales total $2,450.75 across 15 orders...",
  "session_id": "uuid",
  "functions_used": ["get_orders_summary"],
  "timestamp": "2024-01-15T10:30:15Z"
}
```

### Real-Time Voice WebSocket

#### Connect to Voice Stream WebSocket
```
ws://your-domain:8001/ws/voice/stream/{user_id}?token={auth_token}
```

**Audio Streaming Format**:
- **Audio Format**: PCM16, 16kHz, mono
- **Chunk Size**: 1024 bytes
- **Sample Rate**: 16000 Hz

**Send Audio Data**:
```json
{
  "type": "audio_chunk",
  "audio_data": "base64_encoded_audio_data",
  "chunk_index": 0,
  "is_final": false
}
```

**Receive Voice Response**:
```json
{
  "type": "voice_response",
  "audio_data": "base64_encoded_response_audio",
  "text_response": "Today's sales total $2,450.75...",
  "processing_time": 2.3,
  "voice_used": "alloy"
}
```

### Real-Time Conversation Updates

#### Connect to Conversation Updates
```
ws://your-domain:8001/ws/conversation/{user_id}
```

**Start Conversation**:
```json
{
  "type": "start_conversation",
  "conversation_id": "uuid",
  "session_id": "uuid"
}
```

**Receive Status Updates**:
```json
{
  "type": "conversation_status",
  "conversation_id": "uuid",
  "status": "processing_audio",
  "step": "Converting speech to text...",
  "progress": 25.0,
  "timestamp": "2024-01-15T10:30:05Z"
}
```

**AI Thinking Updates**:
```json
{
  "type": "ai_thinking",
  "thinking_phase": "analyzing_request",
  "current_action": "Fetching sales data from Laravel API",
  "progress": 60.0,
  "estimated_remaining": 3.2,
  "functions_in_progress": ["get_orders_summary"],
  "functions_completed": ["authenticate_user"],
  "play_thinking_sound": true,
  "sound_type": "thinking_loop"
}
```

---

## Error Handling

### Standard Error Response Format

All API endpoints return errors in a consistent format:

```json
{
  "error": "error_code",
  "message": "Human-readable error description",
  "details": {
    "field": "specific_field_error",
    "validation_errors": ["Field is required"]
  },
  "request_id": "uuid",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### HTTP Status Codes

| Status Code | Description | Example |
|-------------|-------------|---------|
| `200` | Success | Request completed successfully |
| `201` | Created | Resource created successfully |
| `400` | Bad Request | Invalid request parameters |
| `401` | Unauthorized | Invalid or missing authentication |
| `403` | Forbidden | Insufficient permissions |
| `404` | Not Found | Resource does not exist |
| `422` | Validation Error | Request data validation failed |
| `429` | Rate Limited | Too many requests |
| `500` | Internal Error | Server error occurred |
| `503` | Service Unavailable | Service temporarily unavailable |

### Common Error Codes

#### Authentication Errors
```json
{
  "error": "invalid_token",
  "message": "The provided authentication token is invalid",
  "status_code": 401
}
```

#### Authorization Errors
```json
{
  "error": "insufficient_permissions", 
  "message": "Admin access required for this operation",
  "status_code": 403
}
```

#### Validation Errors
```json
{
  "error": "validation_failed",
  "message": "Request validation failed",
  "details": {
    "voice_preference": ["Must be one of: alloy, echo, fable, onyx, nova, shimmer"],
    "timeout_minutes": ["Must be between 1 and 60"]
  },
  "status_code": 422
}
```

#### Rate Limiting Errors
```json
{
  "error": "rate_limit_exceeded",
  "message": "Too many requests. Please try again later.",
  "details": {
    "limit": 60,
    "window": "60 seconds",
    "retry_after": 45
  },
  "status_code": 429
}
```

#### Service Errors
```json
{
  "error": "ai_service_unavailable",
  "message": "AI service is temporarily unavailable",
  "details": {
    "service": "openai_api",
    "estimated_recovery": "2024-01-15T10:35:00Z"
  },
  "status_code": 503
}
```

---

## Flutter Integration Examples

### Authentication Setup

```dart
class ApiService {
  static const String baseUrl = 'http://your-domain:8001';
  String? _authToken;
  
  void setAuthToken(String token) {
    _authToken = token;
  }
  
  Map<String, String> get _headers => {
    'Content-Type': 'application/json',
    if (_authToken != null) 'Authorization': 'Bearer $_authToken',
  };
  
  Future<Map<String, dynamic>> get(String endpoint) async {
    final response = await http.get(
      Uri.parse('$baseUrl$endpoint'),
      headers: _headers,
    );
    
    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw ApiException.fromResponse(response);
    }
  }
}
```

### Business Chat Integration

```dart
class BusinessChatService {
  final ApiService _apiService;
  
  Future<ChatSession> createChatSession({
    required String sessionName,
    required String businessFocus,
    bool enableVoice = true,
  }) async {
    final response = await _apiService.post(
      '/api/v1/flutter-business/chat/sessions',
      {
        'session_name': sessionName,
        'business_focus': businessFocus,
        'enable_voice': enableVoice,
        'timeout_minutes': 15,
      },
    );
    
    return ChatSession.fromJson(response);
  }
  
  Future<MessageResponse> sendMessage({
    required String sessionId,
    required String message,
    bool enableVoiceResponse = false,
    String voicePreference = 'alloy',
  }) async {
    final response = await _apiService.post(
      '/api/v1/flutter-business/chat/sessions/$sessionId/messages',
      {
        'message': message,
        'enable_voice_response': enableVoiceResponse,
        'voice_preference': voicePreference,
      },
    );
    
    return MessageResponse.fromJson(response);
  }
}
```

### WebSocket Integration

```dart
class WebSocketService {
  WebSocketChannel? _channel;
  StreamController<Map<String, dynamic>> _messageController = 
      StreamController.broadcast();
  
  Stream<Map<String, dynamic>> get messages => _messageController.stream;
  
  Future<void> connect(String userId, String authToken) async {
    final uri = Uri.parse('ws://your-domain:8001/ws/conversation/$userId');
    
    _channel = WebSocketChannel.connect(uri);
    
    _channel!.stream.listen(
      (data) {
        final message = json.decode(data);
        _messageController.add(message);
      },
      onError: (error) {
        print('WebSocket error: $error');
      },
      onDone: () {
        print('WebSocket connection closed');
      },
    );
  }
  
  void sendMessage(Map<String, dynamic> message) {
    if (_channel != null) {
      _channel!.sink.add(json.encode(message));
    }
  }
  
  void startConversation(String conversationId, String sessionId) {
    sendMessage({
      'type': 'start_conversation',
      'conversation_id': conversationId,
      'session_id': sessionId,
    });
  }
  
  void dispose() {
    _channel?.sink.close();
    _messageController.close();
  }
}
```

### Voice Recording Integration

```dart
class VoiceService {
  static const int sampleRate = 16000;
  static const int bitDepth = 16;
  
  Record? _recorder;
  StreamController<Uint8List> _audioController = StreamController();
  
  Stream<Uint8List> get audioStream => _audioController.stream;
  
  Future<void> startRecording() async {
    _recorder = Record();
    
    if (await _recorder!.hasPermission()) {
      await _recorder!.start(
        path: null, // Stream mode
        encoder: AudioEncoder.pcm16bit,
        bitRate: sampleRate * bitDepth,
        samplingRate: sampleRate,
      );
      
      // Start streaming audio data
      _startAudioStreaming();
    }
  }
  
  void _startAudioStreaming() {
    Timer.periodic(Duration(milliseconds: 100), (timer) async {
      if (_recorder?.isRecording == true) {
        // Get audio chunk and add to stream
        final audioData = await _getAudioChunk();
        if (audioData != null) {
          _audioController.add(audioData);
        }
      } else {
        timer.cancel();
      }
    });
  }
  
  Future<void> stopRecording() async {
    await _recorder?.stop();
    _recorder = null;
  }
}
```

### Error Handling

```dart
class ApiException implements Exception {
  final int statusCode;
  final String error;
  final String message;
  final Map<String, dynamic>? details;
  
  ApiException({
    required this.statusCode,
    required this.error,
    required this.message,
    this.details,
  });
  
  factory ApiException.fromResponse(http.Response response) {
    final data = json.decode(response.body);
    
    return ApiException(
      statusCode: response.statusCode,
      error: data['error'] ?? 'unknown_error',
      message: data['message'] ?? 'An error occurred',
      details: data['details'],
    );
  }
  
  bool get isAuthError => statusCode == 401;
  bool get isPermissionError => statusCode == 403;
  bool get isValidationError => statusCode == 422;
  bool get isRateLimited => statusCode == 429;
  bool get isServerError => statusCode >= 500;
  
  @override
  String toString() => 'ApiException: $error - $message';
}
```

### Complete Flutter Widget Example

```dart
class BusinessChatWidget extends StatefulWidget {
  @override
  _BusinessChatWidgetState createState() => _BusinessChatWidgetState();
}

class _BusinessChatWidgetState extends State<BusinessChatWidget> {
  final BusinessChatService _chatService = BusinessChatService();
  final WebSocketService _wsService = WebSocketService();
  final VoiceService _voiceService = VoiceService();
  
  ChatSession? _currentSession;
  List<ChatMessage> _messages = [];
  bool _isRecording = false;
  bool _isProcessing = false;
  
  @override
  void initState() {
    super.initState();
    _initializeServices();
  }
  
  Future<void> _initializeServices() async {
    // Connect to WebSocket for real-time updates
    await _wsService.connect(userId, authToken);
    
    // Listen for conversation updates
    _wsService.messages.listen((message) {
      setState(() {
        if (message['type'] == 'conversation_status') {
          _isProcessing = message['status'] != 'complete';
        }
      });
    });
    
    // Create initial chat session
    await _createChatSession();
  }
  
  Future<void> _createChatSession() async {
    try {
      final session = await _chatService.createChatSession(
        sessionName: 'Business Analytics Session',
        businessFocus: 'general_analytics',
        enableVoice: true,
      );
      
      setState(() {
        _currentSession = session;
      });
      
      // Start WebSocket conversation
      _wsService.startConversation(
        session.sessionId,
        session.sessionId,
      );
      
    } catch (e) {
      _showError('Failed to create chat session: $e');
    }
  }
  
  Future<void> _sendVoiceMessage() async {
    if (_currentSession == null) return;
    
    setState(() {
      _isRecording = true;
      _isProcessing = true;
    });
    
    try {
      // Start recording
      await _voiceService.startRecording();
      
      // Wait for user to finish speaking (implement voice activity detection)
      await Future.delayed(Duration(seconds: 3));
      
      // Stop recording
      await _voiceService.stopRecording();
      
      // The voice processing will happen through WebSocket
      // and status updates will be received through _wsService.messages
      
    } catch (e) {
      _showError('Voice recording failed: $e');
      setState(() {
        _isRecording = false;
        _isProcessing = false;
      });
    }
  }
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Business AI Assistant')),
      body: Column(
        children: [
          // Chat messages
          Expanded(
            child: ListView.builder(
              itemCount: _messages.length,
              itemBuilder: (context, index) {
                return ChatMessageWidget(message: _messages[index]);
              },
            ),
          ),
          
          // Processing indicator
          if (_isProcessing)
            LinearProgressIndicator(),
          
          // Voice controls
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              IconButton(
                onPressed: _isProcessing ? null : _sendVoiceMessage,
                icon: Icon(
                  _isRecording ? Icons.mic : Icons.mic_none,
                  color: _isRecording ? Colors.red : null,
                ),
                iconSize: 48,
              ),
            ],
          ),
        ],
      ),
    );
  }
  
  void _showError(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message)),
    );
  }
  
  @override
  void dispose() {
    _wsService.dispose();
    _voiceService.dispose();
    super.dispose();
  }
}
```

---

## Rate Limits

### Default Rate Limits

| Endpoint Category | Rate Limit | Window |
|------------------|------------|--------|
| General API | 60 requests | 1 minute |
| AI Processing | 10 requests | 1 minute |
| Voice Processing | 5 requests | 1 minute |
| WebSocket Connections | 10 connections | 1 minute |

### Rate Limit Headers

Responses include rate limit information:

```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1642251600
```

---

## Production Considerations

### Security
- Always use HTTPS in production
- Implement proper token rotation
- Use environment variables for sensitive configuration
- Enable CORS restrictions for production domains

### Performance
- Implement client-side caching for frequently accessed data
- Use connection pooling for WebSocket connections
- Implement retry logic with exponential backoff
- Monitor API response times and set appropriate timeouts

### Monitoring
- Track API usage and error rates
- Monitor WebSocket connection health
- Set up alerts for service degradation
- Log important business events for analytics

### Deployment
- Use proper environment configuration
- Implement health checks
- Set up auto-scaling based on usage
- Use CDN for audio file delivery

---

This documentation provides comprehensive integration guidance for Flutter applications. For additional support or questions, please refer to the service logs or contact the development team.