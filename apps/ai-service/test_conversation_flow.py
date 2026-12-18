#!/usr/bin/env python3
"""
Test script for conversation management functionality
"""

import asyncio
import json
from datetime import datetime
from app.database.mongodb import get_mongodb


async def test_conversation_management():
    """Test the conversation management flow"""
    
    print("Testing conversation management flow...")
    
    # Test data
    test_email = "admin@admin.com"
    test_username = "admin"
    
    try:
        # Get database connection
        db = await get_mongodb()
        
        # 1. Create a test conversation
        print("\n1. Creating test conversation...")
        timestamp = int(datetime.now().timestamp())
        conversation_id = f"conv_{test_username}_user_{timestamp}"
        
        conversation_doc = {
            "conversation_id": conversation_id,
            "user_email": test_email,
            "owner_id": test_username,
            "user_id": test_username,
            "conversation_type": "general",
            "status": "active",
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "messages": [
                {
                    "role": "user",
                    "content": "Hello, this is a test message",
                    "timestamp": datetime.now().isoformat(),
                    "message_id": f"msg_{timestamp}_001"
                }
            ]
        }
        
        # Insert conversation
        result = await db.conversations.insert_one(conversation_doc)
        print(f"✓ Created conversation: {conversation_id}")
        
        # 2. Test finding conversation by email
        print("\n2. Testing conversation retrieval by email...")
        username = test_email.split("@")[0]
        
        search_patterns = [
            {"user_email": test_email},
            {"messages.user_email": test_email},
            {"owner_id": test_email},
            {"user_id": test_email},
            {"owner_id": username},
            {"user_id": username},
            {"conversation_id": {"$regex": username, "$options": "i"}},
        ]
        
        conversations_cursor = db.conversations.find({
            "$or": search_patterns
        }).sort("updated_at", -1)
        
        conversations = []
        async for conversation in conversations_cursor:
            conversations.append(conversation)
        
        print(f"✓ Found {len(conversations)} conversations for {test_email}")
        for conv in conversations:
            print(f"  - {conv['conversation_id']} ({len(conv.get('messages', []))} messages)")
        
        # 3. Test adding a message to conversation
        print("\n3. Testing message addition...")
        new_message = {
            "role": "user",
            "content": "This is a second test message",
            "timestamp": datetime.now().isoformat(),
            "message_id": f"msg_{int(datetime.now().timestamp())}_002",
            "user_email": test_email
        }
        
        update_result = await db.conversations.update_one(
            {"conversation_id": conversation_id},
            {
                "$push": {"messages": new_message},
                "$set": {"updated_at": datetime.now()}
            }
        )
        
        if update_result.modified_count > 0:
            print("✓ Successfully added message to conversation")
        else:
            print("✗ Failed to add message to conversation")
        
        # 4. Test deletion functionality
        print("\n4. Testing conversation deletion...")
        
        # First, check if conversation exists with user verification
        deletion_query = {"conversation_id": conversation_id}
        if test_email:
            username = test_email.split("@")[0]
            deletion_query["$or"] = [
                {"user_id": test_email},
                {"owner_id": test_email},
                {"user_email": test_email},
                {"user_id": username},
                {"owner_id": username},
                {"conversation_id": {"$regex": username, "$options": "i"}}
            ]
        
        existing_conv = await db.conversations.find_one(deletion_query)
        if existing_conv:
            print(f"✓ Found conversation to delete: {existing_conv['conversation_id']}")
            
            # Delete the conversation
            delete_result = await db.conversations.delete_one(deletion_query)
            if delete_result.deleted_count > 0:
                print("✓ Successfully deleted conversation")
            else:
                print("✗ Failed to delete conversation")
        else:
            print("✗ No conversation found to delete")
        
        # 5. Verify deletion
        print("\n5. Verifying deletion...")
        remaining_conv = await db.conversations.find_one({"conversation_id": conversation_id})
        if remaining_conv:
            print("✗ Conversation still exists after deletion")
        else:
            print("✓ Conversation successfully deleted")
            
    except Exception as e:
        print(f"✗ Error during test: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_conversation_management())