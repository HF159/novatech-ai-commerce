#!/usr/bin/env python3
"""
Check if conversations are being saved properly
"""

import asyncio
from app.database.mongodb import get_mongodb

async def check_saved_conversations():
    """Check if conversations are being saved"""
    
    print("🔍 Checking Saved Conversations")
    print("=" * 40)
    
    try:
        # Get database connection
        db = await get_mongodb()
        
        # Find all conversations
        conversations = await db.conversations.find({}).sort("updated_at", -1).limit(10).to_list(length=10)
        
        print(f"📊 Found {len(conversations)} conversations in database")
        
        for i, conv in enumerate(conversations, 1):
            conversation_id = conv.get("conversation_id", "unknown")
            user_id = conv.get("user_id", "unknown")
            message_count = len(conv.get("messages", []))
            created_at = conv.get("created_at", "unknown")
            updated_at = conv.get("updated_at", "unknown")
            
            print(f"\n{i}. Conversation: {conversation_id}")
            print(f"   User: {user_id}")
            print(f"   Messages: {message_count}")
            print(f"   Created: {created_at}")
            print(f"   Updated: {updated_at}")
            
            # Show first and last messages
            messages = conv.get("messages", [])
            if messages:
                first_msg = messages[0]
                last_msg = messages[-1]
                
                print(f"   First message: {first_msg.get('role', 'unknown')} - {first_msg.get('content', '')[:50]}...")
                if len(messages) > 1:
                    print(f"   Last message: {last_msg.get('role', 'unknown')} - {last_msg.get('content', '')[:50]}...")
        
        # Check for specific conversation ID from your logs
        specific_id = "conv_admin_user_1752770414"
        specific_conv = await db.conversations.find_one({"conversation_id": specific_id})
        
        if specific_conv:
            print(f"\n✅ Found your specific conversation: {specific_id}")
            messages = specific_conv.get("messages", [])
            print(f"   It has {len(messages)} messages")
            
            for i, msg in enumerate(messages, 1):
                role = msg.get("role", "unknown")
                content = msg.get("content", "")[:100] + "..." if len(msg.get("content", "")) > 100 else msg.get("content", "")
                timestamp = msg.get("timestamp", "unknown")
                print(f"   Message {i}: {role.upper()} - {content}")
                print(f"      Timestamp: {timestamp}")
        else:
            print(f"\n❌ Could not find conversation: {specific_id}")
            
    except Exception as e:
        print(f"❌ Error checking conversations: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(check_saved_conversations())