#!/usr/bin/env python3
"""
Simple WebSocket test to verify AI functionality is working
"""

import asyncio
import websockets
import json
import time
import sys
import os

# Add the app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

async def test_websocket_simple():
    """Test the simple WebSocket endpoint without authentication"""
    print("🧪 Testing simple WebSocket endpoint...")
    
    try:
        # Test the /ws/test endpoint
        uri = "ws://localhost:3001/ws/test"
        
        print(f"Connecting to {uri}...")
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket connected!")
            
            # Receive welcome message
            welcome_msg = await websocket.recv()
            welcome_data = json.loads(welcome_msg)
            print(f"📨 Received welcome: {welcome_data.get('message')}")
            
            # Send a test message
            test_message = {
                "type": "test",
                "content": "Hello AI!"
            }
            
            print(f"📤 Sending: {test_message['content']}")
            await websocket.send(json.dumps(test_message))
            
            # Receive response
            response_msg = await websocket.recv()
            response_data = json.loads(response_msg)
            print(f"📨 Received response: {response_data.get('response')}")
            
            print("✅ Simple WebSocket test completed successfully!")
            return True
            
    except Exception as e:
        print(f"❌ WebSocket test failed: {str(e)}")
        return False

async def test_websocket_chat():
    """Test the chat WebSocket endpoint (requires auth)"""
    print("\n🤖 Testing chat WebSocket endpoint...")
    
    try:
        # Test the /ws/chat/test endpoint which doesn't require auth
        uri = "ws://localhost:3001/ws/chat/test?user_id=test_user"
        
        print(f"Connecting to {uri}...")
        async with websockets.connect(uri) as websocket:
            print("✅ Chat WebSocket connected!")
            
            # Receive welcome message
            welcome_msg = await websocket.recv()
            welcome_data = json.loads(welcome_msg)
            print(f"📨 Received: {welcome_data.get('content')}")
            
            # Send a chat message
            chat_message = {
                "type": "chat",
                "content": "Show me some products"
            }
            
            print(f"📤 Sending chat: {chat_message['content']}")
            await websocket.send(json.dumps(chat_message))
            
            # Receive AI response
            response_msg = await websocket.recv()
            response_data = json.loads(response_msg)
            print(f"📨 AI Response: {response_data.get('content')}")
            
            print("✅ Chat WebSocket test completed successfully!")
            return True
            
    except Exception as e:
        print(f"❌ Chat WebSocket test failed: {str(e)}")
        return False

async def test_with_server_start():
    """Start server and run tests"""
    import subprocess
    import time
    
    print("🚀 Starting FastAPI server...")
    
    # Start the server in the background
    server_process = subprocess.Popen([
        os.path.join("venv", "Scripts", "python.exe"),
        "-m", "uvicorn", 
        "app.main:app", 
        "--host", "0.0.0.0", 
        "--port", "3001"
    ], cwd=os.getcwd())
    
    # Wait for server to start
    print("⏳ Waiting for server to start...")
    await asyncio.sleep(5)
    
    try:
        # Run tests
        test1_passed = await test_websocket_simple()
        test2_passed = await test_websocket_chat()
        
        return test1_passed and test2_passed
        
    finally:
        # Clean up - terminate server
        print("🛑 Stopping server...")
        server_process.terminate()
        try:
            server_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server_process.kill()

async def test_existing_server():
    """Test assuming server is already running"""
    print("🔍 Testing existing server...")
    
    # Run tests
    test1_passed = await test_websocket_simple()
    test2_passed = await test_websocket_chat()
    
    return test1_passed and test2_passed

async def main():
    """Main test runner"""
    print("🚀 WebSocket & AI Integration Test")
    print("=" * 50)
    
    # First try testing with existing server
    try:
        result = await test_existing_server()
        if result:
            print("\n🎉 All tests passed with existing server!")
            return True
    except Exception as e:
        print(f"⚠️  Existing server test failed: {str(e)}")
    
    # If that fails, try starting our own server
    try:
        result = await test_with_server_start()
        if result:
            print("\n🎉 All tests passed with new server!")
            return True
        else:
            print("\n❌ Tests failed")
            return False
    except Exception as e:
        print(f"❌ Server start test failed: {str(e)}")
        return False

if __name__ == "__main__":
    result = asyncio.run(main())
    sys.exit(0 if result else 1)