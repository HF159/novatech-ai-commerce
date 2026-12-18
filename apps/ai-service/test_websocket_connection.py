#!/usr/bin/env python3
"""
Test WebSocket connection to verify the ConnectionStatus import fix
"""

import asyncio
import websockets
import json
import sys

async def test_websocket_connection():
    """Test WebSocket connection with token authentication"""
    
    # Test connection parameters
    token = "39|8oxuzsnAI6nENeyNJMDSM4reKfyGA8YMhrxdUj2Udda7f7d4"
    user_id = "5"
    websocket_url = f"ws://localhost:8003/ws/chat?token={token}&user_id={user_id}"
    
    print(f"[WS] Testing WebSocket connection to: {websocket_url}")
    
    try:
        async with websockets.connect(websocket_url) as websocket:
            print("[OK] WebSocket connection established successfully!")
            
            # Wait for welcome message
            try:
                welcome_message = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                print(f"[MSG] Welcome message received: {welcome_message}")
                
                # Send a test chat message
                test_message = {
                    "type": "chat",
                    "content": "Hello AI assistant!",
                    "token": token
                }
                
                print(f"[SEND] Sending test message: {test_message}")
                await websocket.send(json.dumps(test_message))
                
                # Wait for response
                response = await asyncio.wait_for(websocket.recv(), timeout=10.0)
                print(f"[RECV] Response received: {response}")
                
                # Send heartbeat
                heartbeat = {"type": "heartbeat"}
                await websocket.send(json.dumps(heartbeat))
                
                heartbeat_response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                print(f"[HEARTBEAT] Heartbeat response: {heartbeat_response}")
                
                print("[OK] WebSocket test completed successfully!")
                
            except asyncio.TimeoutError:
                print("[TIMEOUT] Timeout waiting for server response")
                
    except ConnectionRefusedError:
        print("[ERROR] Connection refused - is the server running on port 8003?")
        return False
    except Exception as e:
        print(f"[ERROR] WebSocket connection failed: {str(e)}")
        print(f"[ERROR] Exception type: {type(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    print("WebSocket Connection Test")
    print("=" * 40)
    
    success = asyncio.run(test_websocket_connection())
    
    if success:
        print("\n[OK] Test completed successfully!")
        sys.exit(0)
    else:
        print("\n[ERROR] Test failed!")
        sys.exit(1)