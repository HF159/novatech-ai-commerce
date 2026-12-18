#!/usr/bin/env python3
"""
Test script to verify that chat history is working correctly
"""

import asyncio
import httpx
import json
from datetime import datetime

BASE_URL = "http://localhost:8002"
ADMIN_TOKEN = "test_admin_token"

async def test_chat_history_fix():
    """Test that conversation history is properly maintained"""
    
    headers = {
        "Authorization": f"Bearer {ADMIN_TOKEN}",
        "Content-Type": "application/json"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        
        print("TESTING: Chat History Fix...")
        print("=" * 50)
        
        # Step 1: Send first message (should generate conversation_id)
        print("\n1. Sending first message...")
        first_message = {
            "message": "Hello, this is my first message",
            "conversation_id": None
        }
        
        response = await client.post(
            f"{BASE_URL}/api/v1/business-ai/text-query",
            headers=headers,
            json=first_message
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS: First message sent successfully")
            print(f"Response: {data['response'][:100]}...")
            
            # Extract conversation_id from response
            conversation_id = data.get('conversation_id')
            print(f"Conversation ID: {conversation_id}")
            
            if not conversation_id:
                print("ERROR: No conversation_id returned!")
                return False
                
        else:
            print(f"ERROR: First message failed: {response.text}")
            return False
        
        # Step 2: Send second message with same conversation_id
        print("\n2. Sending second message with conversation_id...")
        second_message = {
            "message": "This is my second message. Do you remember my first message?",
            "conversation_id": conversation_id
        }
        
        response = await client.post(
            f"{BASE_URL}/api/v1/business-ai/text-query",
            headers=headers,
            json=second_message
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS: Second message sent successfully")
            print(f"Response: {data['response'][:200]}...")
            
            # Check if conversation_id is maintained
            returned_conv_id = data.get('conversation_id')
            print(f"Returned Conversation ID: {returned_conv_id}")
            
            if returned_conv_id == conversation_id:
                print("SUCCESS: Conversation ID maintained correctly")
            else:
                print(f"ERROR: Conversation ID mismatch! Expected: {conversation_id}, Got: {returned_conv_id}")
                
        else:
            print(f"ERROR: Second message failed: {response.text}")
            return False
        
        # Step 3: Get conversation history
        print("\n3. Retrieving conversation history...")
        
        response = await client.get(
            f"{BASE_URL}/api/v1/business-ai/conversations/{conversation_id}/history",
            headers=headers
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS: Conversation history retrieved successfully")
            print(f"Message count: {data['message_count']}")
            
            messages = data.get('messages', [])
            print(f"Messages in history:")
            for i, msg in enumerate(messages):
                role = msg.get('role', 'unknown')
                content = msg.get('content', '')[:50] + "..." if len(msg.get('content', '')) > 50 else msg.get('content', '')
                print(f"   {i+1}. [{role}]: {content}")
            
            # Check if we have both user messages
            user_messages = [msg for msg in messages if msg.get('role') == 'user']
            if len(user_messages) >= 2:
                print("SUCCESS: Both user messages found in history")
                
                # Check if first message is there
                first_msg_found = any("first message" in msg.get('content', '') for msg in user_messages)
                second_msg_found = any("second message" in msg.get('content', '') for msg in user_messages)
                
                if first_msg_found and second_msg_found:
                    print("SUCCESS: Both messages content verified in history")
                else:
                    print("ERROR: Message content not found in history")
                    print(f"   First message found: {first_msg_found}")
                    print(f"   Second message found: {second_msg_found}")
                    
            else:
                print(f"ERROR: Expected at least 2 user messages, found {len(user_messages)}")
                
        else:
            print(f"ERROR: Failed to get conversation history: {response.text}")
            return False
        
        # Step 4: Send third message to test context
        print("\n4. Sending third message to test context awareness...")
        third_message = {
            "message": "What did I say in my first message?",
            "conversation_id": conversation_id
        }
        
        response = await client.post(
            f"{BASE_URL}/api/v1/business-ai/text-query",
            headers=headers,
            json=third_message
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS: Third message sent successfully")
            print(f"Response: {data['response'][:200]}...")
            
            # Check if AI can reference previous messages
            response_text = data['response'].lower()
            context_keywords = ['first message', 'hello', 'remember', 'you said', 'mentioned']
            
            if any(keyword in response_text for keyword in context_keywords):
                print("SUCCESS: AI shows context awareness!")
            else:
                print("WARNING: AI response doesn't show clear context awareness")
                print(f"   Response: {data['response']}")
                
        else:
            print(f"ERROR: Third message failed: {response.text}")
            return False
        
        print("\nCHAT HISTORY FIX TEST COMPLETED!")
        print("=" * 50)
        
        return True

if __name__ == "__main__":
    asyncio.run(test_chat_history_fix())