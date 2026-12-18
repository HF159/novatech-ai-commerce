#!/usr/bin/env python3
"""
Demonstration script showing how to use the conversation system
"""

import json
import asyncio
from datetime import datetime


def demo_api_usage():
    """Demonstrate how to use the conversation API endpoints"""
    
    print("🎭 Conversation System Usage Demo")
    print("=" * 50)
    
    print("\n📝 This demo shows how to use the conversation system APIs:")
    print("   (Note: This is a simulation - in real usage, you'd make HTTP requests)")
    
    # Demo 1: Create a new conversation
    print("\n1️⃣ CREATE A NEW CONVERSATION")
    print("-" * 30)
    
    create_request = {
        "email": "admin@admin.com",
        "initial_message": "Hello, I need help analyzing my business performance",
        "conversation_type": "general"
    }
    
    print("📤 POST /api/v1/business-ai/conversations/create")
    print(f"Request Body: {json.dumps(create_request, indent=2)}")
    
    # Simulated response
    create_response = {
        "success": True,
        "conversation_id": "conv_admin_user_1705123456",
        "email": "admin@admin.com",
        "conversation_type": "general",
        "message_count": 2,
        "created_at": "2024-01-13T10:30:00",
        "initial_message_added": True,
        "ai_response": {
            "content": "Hello! I'm here to help you analyze your business performance. I can provide insights on sales trends, customer analytics, inventory management, and more. What specific aspect of your business would you like to focus on?",
            "message_id": "resp_1705123456_001",
            "processing_time": 1.2,
            "tokens_used": 145,
            "user_intent": "business_analytics_request",
            "function_calls": [],
            "timestamp": "2024-01-13T10:30:01"
        }
    }
    
    print(f"📥 Response: {json.dumps(create_response, indent=2)}")
    conversation_id = create_response["conversation_id"]
    
    # Demo 2: Continue the conversation
    print("\n\n2️⃣ CONTINUE THE CONVERSATION")
    print("-" * 30)
    
    continue_request = {
        "conversation_id": conversation_id,
        "message": "Can you show me my sales data for this month and identify any trends?",
        "email": "admin@admin.com"
    }
    
    print("📤 POST /api/v1/business-ai/conversations/continue")
    print(f"Request Body: {json.dumps(continue_request, indent=2)}")
    
    # Simulated response with function call
    continue_response = {
        "success": True,
        "conversation_id": conversation_id,
        "user_message_added": {
            "role": "user",
            "content": "Can you show me my sales data for this month and identify any trends?",
            "timestamp": "2024-01-13T10:32:00",
            "message_id": "msg_1705123456_003",
            "user_email": "admin@admin.com"
        },
        "ai_response": {
            "content": "I'll analyze your sales data for this month and identify key trends for you. Let me retrieve the latest information from your system.\n\nBased on the data I've retrieved, here are your current month's sales insights:\n\n📊 **Sales Summary:**\n- Total Sales: $15,420\n- Total Orders: 78\n- Average Order Value: $197.69\n\n📈 **Key Trends:**\n- Sales are up 12% compared to last month\n- Weekend sales show 23% higher conversion rates\n- Mobile orders account for 67% of total sales\n- Top category: Electronics (34% of sales)\n\n**Recommendations:**\n1. Focus marketing efforts on weekends\n2. Optimize mobile checkout experience\n3. Expand electronics inventory\n\nWould you like me to dive deeper into any specific aspect of this data?",
            "message_id": "resp_1705123456_002",
            "processing_time": 2.8,
            "tokens_used": 285,
            "user_intent": "sales_data_analysis",
            "function_calls": [
                {
                    "name": "get_sales_analytics",
                    "arguments": {
                        "time_period": "current_month",
                        "include_trends": True
                    },
                    "result": {
                        "total_sales": 15420,
                        "total_orders": 78,
                        "growth_rate": 0.12,
                        "top_category": "Electronics"
                    }
                }
            ],
            "timestamp": "2024-01-13T10:32:03"
        },
        "total_messages": 4,
        "updated_at": "2024-01-13T10:32:03",
        "conversation_status": "active"
    }
    
    print(f"📥 Response: {json.dumps(continue_response, indent=2)}")
    
    # Demo 3: Get conversation history
    print("\n\n3️⃣ GET CONVERSATION HISTORY")
    print("-" * 30)
    
    print(f"📤 GET /api/v1/business-ai/conversations/{conversation_id}/history")
    
    # Simulated response
    history_response = {
        "success": True,
        "conversation_id": conversation_id,
        "message_count": 4,
        "messages": [
            {
                "role": "user",
                "content": "Hello, I need help analyzing my business performance",
                "timestamp": "2024-01-13T10:30:00",
                "message_id": "msg_1705123456_001"
            },
            {
                "role": "assistant",
                "content": "Hello! I'm here to help you analyze your business performance. I can provide insights on sales trends, customer analytics, inventory management, and more. What specific aspect of your business would you like to focus on?",
                "timestamp": "2024-01-13T10:30:01",
                "message_id": "resp_1705123456_001"
            },
            {
                "role": "user",
                "content": "Can you show me my sales data for this month and identify any trends?",
                "timestamp": "2024-01-13T10:32:00",
                "message_id": "msg_1705123456_003"
            },
            {
                "role": "assistant",
                "content": "I'll analyze your sales data for this month and identify key trends for you...",
                "timestamp": "2024-01-13T10:32:03",
                "message_id": "resp_1705123456_002"
            }
        ],
        "created_at": "2024-01-13T10:30:00",
        "updated_at": "2024-01-13T10:32:03"
    }
    
    print(f"📥 Response: {json.dumps(history_response, indent=2)}")
    
    # Demo 4: Get all conversations for a user
    print("\n\n4️⃣ GET ALL CONVERSATIONS FOR USER")
    print("-" * 30)
    
    print("📤 GET /api/v1/business-ai/conversations/user/admin@admin.com")
    
    # Simulated response
    user_conversations_response = {
        "success": True,
        "email": "admin@admin.com",
        "conversation_count": 3,
        "conversations": [
            {
                "conversation_id": conversation_id,
                "message_count": 4,
                "created_at": "2024-01-13T10:30:00",
                "updated_at": "2024-01-13T10:32:03",
                "preview": "Hello, I need help analyzing my business performance",
                "last_activity": "2024-01-13T10:32:03"
            },
            {
                "conversation_id": "conv_admin_user_1705120000",
                "message_count": 6,
                "created_at": "2024-01-13T09:15:00",
                "updated_at": "2024-01-13T09:25:00",
                "preview": "I need help with inventory management",
                "last_activity": "2024-01-13T09:25:00"
            },
            {
                "conversation_id": "conv_admin_user_1705110000",
                "message_count": 2,
                "created_at": "2024-01-13T08:00:00",
                "updated_at": "2024-01-13T08:02:00",
                "preview": "What are my top selling products?",
                "last_activity": "2024-01-13T08:02:00"
            }
        ],
        "retrieved_at": "2024-01-13T10:35:00"
    }
    
    print(f"📥 Response: {json.dumps(user_conversations_response, indent=2)}")
    
    # Demo 5: Delete a conversation
    print("\n\n5️⃣ DELETE A CONVERSATION")
    print("-" * 30)
    
    print(f"📤 DELETE /api/v1/business-ai/conversations/{conversation_id}?email=admin@admin.com")
    
    # Simulated response
    delete_response = {
        "success": True,
        "message": "Conversation deleted successfully",
        "conversation_id": conversation_id,
        "email": "admin@admin.com",
        "deleted_at": "2024-01-13T10:36:00"
    }
    
    print(f"📥 Response: {json.dumps(delete_response, indent=2)}")
    
    # Summary
    print("\n\n🎯 CONVERSATION SYSTEM FEATURES")
    print("=" * 50)
    print("✅ Create conversations with automatic AI responses")
    print("✅ Continue conversations with full context preservation")
    print("✅ AI remembers conversation history and context")
    print("✅ Function calling for business data access")
    print("✅ Retrieve conversation history")
    print("✅ List all conversations for a user")
    print("✅ Delete conversations with proper authentication")
    print("✅ Real-time business analytics and insights")
    print("✅ Email-based user identification and access control")
    
    print("\n🚀 The conversation system is ready for production use!")
    print("   You can now create, continue, and manage AI conversations")
    print("   with full business intelligence capabilities.")


if __name__ == "__main__":
    demo_api_usage()