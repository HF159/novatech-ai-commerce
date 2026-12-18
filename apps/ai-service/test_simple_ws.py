#!/usr/bin/env python3
"""
Simple WebSocket test to verify AI functionality is working
"""

import asyncio
import websockets
import json
import time

async def test_websocket_simple():
    """Test the simple WebSocket endpoint without authentication"""
    print("Testing simple WebSocket endpoint...")
    
    try:
        # Test the /ws/test endpoint
        uri = "ws://localhost:3001/ws/test"
        
        print(f"Connecting to {uri}...")
        async with websockets.connect(uri) as websocket:
            print("WebSocket connected!")
            
            # Receive welcome message
            welcome_msg = await websocket.recv()
            welcome_data = json.loads(welcome_msg)
            print(f"Received welcome: {welcome_data.get('message')}")
            
            # Send a test message
            test_message = "Hello from test!"
            
            print(f"Sending: {test_message}")
            await websocket.send(test_message)
            
            # Receive response
            response_msg = await websocket.recv()
            response_data = json.loads(response_msg)
            print(f"Received response: {response_data.get('response')}")
            
            print("Simple WebSocket test completed successfully!")
            return True
            
    except Exception as e:
        print(f"WebSocket test failed: {str(e)}")
        return False

async def test_websocket_chat():
    """Test the chat WebSocket endpoint (requires auth)"""
    print("\nTesting chat WebSocket endpoint...")
    
    try:
        # Test the /ws/chat/test endpoint which doesn't require auth
        uri = "ws://localhost:3001/ws/chat/test?user_id=test_user"
        
        print(f"Connecting to {uri}...")
        async with websockets.connect(uri) as websocket:
            print("Chat WebSocket connected!")
            
            # Receive welcome message
            welcome_msg = await websocket.recv()
            welcome_data = json.loads(welcome_msg)
            print(f"Received: {welcome_data.get('content')}")
            
            # Send a chat message
            chat_message = {
                "content": "Show me some electronics products"
            }
            
            print(f"Sending chat: {chat_message['content']}")
            await websocket.send(json.dumps(chat_message))
            
            # Receive AI response
            response_msg = await websocket.recv()
            response_data = json.loads(response_msg)
            print(f"AI Response: {response_data.get('content')}")
            
            print("Chat WebSocket test completed successfully!")
            return True
            
    except Exception as e:
        print(f"Chat WebSocket test failed: {str(e)}")
        return False

async def main():
    """Main test runner"""
    print("WebSocket & AI Integration Test")
    print("=" * 50)
    
    # Run tests
    test1_passed = await test_websocket_simple()
    test2_passed = await test_websocket_chat()
    
    if test1_passed and test2_passed:
        print("\nAll tests passed!")
        return True
    else:
        print("\nSome tests failed")
        return False

if __name__ == "__main__":
    result = asyncio.run(main())
    exit(0 if result else 1)