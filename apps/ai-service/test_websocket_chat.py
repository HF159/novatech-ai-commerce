#!/usr/bin/env python3
"""
WebSocket Chat Test Script

Test the AI chat system with business intelligence queries.
"""

import asyncio
import websockets
import json
import sys

async def test_websocket_chat():
    """Test WebSocket chat functionality"""
    
    # Test queries for business intelligence
    test_queries = [
        "What are my sales this month?",
        "How many products do I have in stock?", 
        "Show me my customer analytics",
        "What's my inventory status?",
        "Give me a sales forecast",
        "Which products need restocking?"
    ]
    
    try:
        # Connect to WebSocket test endpoint (now uses real AI)
        uri = "ws://localhost:3001/ws/chat/test?user_id=test_business_user"
        print(f"🔗 Connecting to WebSocket: {uri}")
        
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket connected successfully")
            
            for i, query in enumerate(test_queries, 1):
                print(f"\n📤 Test {i}: Sending query: '{query}'")
                
                # Send message
                message = {
                    "type": "chat",
                    "content": query
                }
                await websocket.send(json.dumps(message))
                
                # Wait for response
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=30)
                    response_data = json.loads(response)
                    
                    if response_data.get("type") == "chat":
                        print(f"✅ Received AI response: {response_data.get('content', '')[:100]}...")
                        
                        # Check for recommendations
                        if response_data.get("recommendations"):
                            print(f"📊 Recommendations included: {len(response_data['recommendations'])}")
                            
                    elif response_data.get("type") == "error":
                        print(f"❌ Error response: {response_data.get('message', '')}")
                        
                except asyncio.TimeoutError:
                    print(f"⏰ Timeout waiting for response to: '{query}'")
                    
                # Wait between queries
                await asyncio.sleep(2)
                
    except Exception as e:
        print(f"❌ WebSocket test failed: {str(e)}")
        return False
    
    print("\n🎉 WebSocket chat test completed!")
    return True

if __name__ == "__main__":
    print("🚀 Starting WebSocket Chat Test")
    print("="*50)
    print("Make sure your FastAPI server is running on localhost:3001")
    print("="*50)
    
    asyncio.run(test_websocket_chat())