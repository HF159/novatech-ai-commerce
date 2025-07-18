#!/usr/bin/env python3
"""
Test script for /text-query endpoint conversation functionality

This script tests:
1. Creating a new conversation when no conversation_id is provided
2. Properly saving and retrieving conversation history
3. Verifying that history context is maintained across multiple exchanges
4. Testing conversation persistence and retrieval
"""

import asyncio
import json
import httpx
import time
from datetime import datetime
from typing import Dict, Any, Optional

# Configuration
BASE_URL = "http://localhost:8001"
ADMIN_TOKEN = "dummy_admin_token"  # The endpoint doesn't actually validate this yet
TEST_EMAIL = "admin@admin.com"

class ConversationTester:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        self.conversation_id = None
        self.test_results = []
        
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
        
    def log_test(self, test_name: str, success: bool, details: str = ""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"    {details}")
        self.test_results.append({
            "test": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })
        
    async def test_text_query_endpoint(self, message: str, conversation_id: Optional[str] = None) -> Dict[str, Any]:
        """Test the /text-query endpoint"""
        url = f"{BASE_URL}/api/v1/business-ai/text-query"
        headers = {
            "Authorization": f"Bearer {ADMIN_TOKEN}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "message": message
        }
        
        if conversation_id:
            payload["conversation_id"] = conversation_id
            
        try:
            response = await self.client.post(url, headers=headers, json=payload)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ HTTP Error {response.status_code}: {response.text}")
                return {"error": f"HTTP {response.status_code}: {response.text}"}
                
        except Exception as e:
            print(f"❌ Request failed: {str(e)}")
            return {"error": str(e)}
            
    async def get_conversation_history(self, conversation_id: str) -> Dict[str, Any]:
        """Get conversation history via the API"""
        url = f"{BASE_URL}/api/v1/business-ai/conversations/{conversation_id}/history"
        
        try:
            response = await self.client.get(url)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ History HTTP Error {response.status_code}: {response.text}")
                return {"error": f"HTTP {response.status_code}: {response.text}"}
                
        except Exception as e:
            print(f"❌ History request failed: {str(e)}")
            return {"error": str(e)}
            
    async def test_new_conversation_creation(self):
        """Test 1: Create a new conversation when no conversation_id is provided"""
        print("\n🧪 TEST 1: New Conversation Creation")
        print("=" * 50)
        
        # Send first message without conversation_id
        first_message = "Hello, I need help with my business analytics. Can you tell me about sales trends?"
        
        response = await self.test_text_query_endpoint(first_message)
        
        if "error" in response:
            self.log_test("New conversation creation", False, f"Error: {response['error']}")
            return False
            
        # Check if conversation_id was generated
        if "conversation_id" in response and response["conversation_id"]:
            self.conversation_id = response["conversation_id"]
            self.log_test("New conversation creation", True, f"Generated conversation_id: {self.conversation_id}")
            
            # Verify response content
            if "response" in response and response["response"]:
                self.log_test("AI response generation", True, f"Response: {response['response'][:100]}...")
            else:
                self.log_test("AI response generation", False, "No response content")
                
            return True
        else:
            self.log_test("New conversation creation", False, "No conversation_id in response")
            return False
            
    async def test_conversation_persistence(self):
        """Test 2: Verify conversation is saved and can be retrieved"""
        print("\n🧪 TEST 2: Conversation Persistence")
        print("=" * 50)
        
        if not self.conversation_id:
            self.log_test("Conversation persistence", False, "No conversation_id from previous test")
            return False
            
        # Wait a moment for database write
        await asyncio.sleep(1)
        
        # Get conversation history
        history = await self.get_conversation_history(self.conversation_id)
        
        if "error" in history:
            self.log_test("Conversation persistence", False, f"Error retrieving history: {history['error']}")
            return False
            
        # Verify conversation exists and has messages
        if "messages" in history and len(history["messages"]) > 0:
            messages = history["messages"]
            self.log_test("Conversation persistence", True, f"Found {len(messages)} messages in history")
            
            # Check for user and assistant messages
            user_messages = [m for m in messages if m.get("role") == "user"]
            assistant_messages = [m for m in messages if m.get("role") == "assistant"]
            
            if user_messages:
                self.log_test("User message saved", True, f"User messages: {len(user_messages)}")
            else:
                self.log_test("User message saved", False, "No user messages found")
                
            if assistant_messages:
                self.log_test("Assistant message saved", True, f"Assistant messages: {len(assistant_messages)}")
            else:
                self.log_test("Assistant message saved", False, "No assistant messages found")
                
            return True
        else:
            self.log_test("Conversation persistence", False, "No messages found in history")
            return False
            
    async def test_conversation_continuation(self):
        """Test 3: Continue existing conversation with history context"""
        print("\n🧪 TEST 3: Conversation Continuation")
        print("=" * 50)
        
        if not self.conversation_id:
            self.log_test("Conversation continuation", False, "No conversation_id from previous test")
            return False
            
        # Send follow-up message that references previous context
        follow_up_message = "Based on what we discussed, can you give me more specific metrics?"
        
        response = await self.test_text_query_endpoint(follow_up_message, self.conversation_id)
        
        if "error" in response:
            self.log_test("Conversation continuation", False, f"Error: {response['error']}")
            return False
            
        # Verify conversation_id is maintained
        if response.get("conversation_id") == self.conversation_id:
            self.log_test("Conversation ID maintained", True, "Same conversation_id returned")
        else:
            self.log_test("Conversation ID maintained", False, 
                         f"Expected: {self.conversation_id}, Got: {response.get('conversation_id')}")
            
        # Verify response exists
        if "response" in response and response["response"]:
            self.log_test("Follow-up response", True, f"Response: {response['response'][:100]}...")
        else:
            self.log_test("Follow-up response", False, "No response content")
            
        return True
        
    async def test_updated_conversation_history(self):
        """Test 4: Verify updated conversation history includes all messages"""
        print("\n🧪 TEST 4: Updated Conversation History")
        print("=" * 50)
        
        if not self.conversation_id:
            self.log_test("Updated history", False, "No conversation_id from previous test")
            return False
            
        # Wait for database update
        await asyncio.sleep(1)
        
        # Get updated conversation history
        history = await self.get_conversation_history(self.conversation_id)
        
        if "error" in history:
            self.log_test("Updated history", False, f"Error: {history['error']}")
            return False
            
        # Should now have messages from both exchanges
        if "messages" in history:
            messages = history["messages"]
            message_count = len(messages)
            
            # We expect at least 4 messages: 2 user messages + 2 assistant messages
            if message_count >= 4:
                self.log_test("Updated history", True, f"Found {message_count} messages (expected >= 4)")
                
                # Print conversation flow for verification
                print("\n📝 Conversation Flow:")
                for i, msg in enumerate(messages, 1):
                    role = msg.get("role", "unknown")
                    content = msg.get("content", "")[:100]
                    timestamp = msg.get("timestamp", "")
                    print(f"  {i}. [{role}] {content}... ({timestamp})")
                    
                return True
            else:
                self.log_test("Updated history", False, f"Expected >= 4 messages, got {message_count}")
                return False
        else:
            self.log_test("Updated history", False, "No messages in history")
            return False
            
    async def test_conversation_context_usage(self):
        """Test 5: Verify AI uses conversation context (contextual follow-up)"""
        print("\n🧪 TEST 5: Conversation Context Usage")
        print("=" * 50)
        
        if not self.conversation_id:
            self.log_test("Context usage", False, "No conversation_id from previous test")
            return False
            
        # Send a message that specifically references previous conversation
        contextual_message = "What was my first question about?"
        
        response = await self.test_text_query_endpoint(contextual_message, self.conversation_id)
        
        if "error" in response:
            self.log_test("Context usage", False, f"Error: {response['error']}")
            return False
            
        # Check if response references previous context
        ai_response = response.get("response", "").lower()
        
        # Look for contextual indicators (the AI should reference the previous business/sales question)
        context_indicators = ["business", "sales", "analytics", "trends", "first", "previous", "earlier"]
        found_context = any(indicator in ai_response for indicator in context_indicators)
        
        if found_context:
            self.log_test("Context usage", True, "AI response shows awareness of previous context")
        else:
            self.log_test("Context usage", False, "AI response doesn't seem to reference previous context")
            
        print(f"📄 AI Response: {ai_response[:200]}...")
        return True
        
    async def test_multiple_conversation_flow(self):
        """Test 6: Test a longer conversation flow with multiple exchanges"""
        print("\n🧪 TEST 6: Multiple Conversation Flow")
        print("=" * 50)
        
        if not self.conversation_id:
            self.log_test("Multiple flow", False, "No conversation_id from previous test")
            return False
            
        # Test several more exchanges
        test_messages = [
            "Can you help me with inventory management?",
            "What are the most popular products?",
            "How can I improve customer retention?"
        ]
        
        success_count = 0
        
        for i, message in enumerate(test_messages, 1):
            print(f"\n  Exchange {i}: {message}")
            
            response = await self.test_text_query_endpoint(message, self.conversation_id)
            
            if "error" not in response and "response" in response:
                success_count += 1
                print(f"    ✅ Response: {response['response'][:100]}...")
            else:
                print(f"    ❌ Failed: {response.get('error', 'Unknown error')}")
                
            # Small delay between messages
            await asyncio.sleep(0.5)
            
        if success_count == len(test_messages):
            self.log_test("Multiple flow", True, f"All {success_count} exchanges successful")
        else:
            self.log_test("Multiple flow", False, f"Only {success_count}/{len(test_messages)} exchanges successful")
            
        return success_count == len(test_messages)
        
    async def test_final_conversation_state(self):
        """Test 7: Final verification of complete conversation state"""
        print("\n🧪 TEST 7: Final Conversation State")
        print("=" * 50)
        
        if not self.conversation_id:
            self.log_test("Final state", False, "No conversation_id from previous test")
            return False
            
        # Get final conversation history
        history = await self.get_conversation_history(self.conversation_id)
        
        if "error" in history:
            self.log_test("Final state", False, f"Error: {history['error']}")
            return False
            
        if "messages" in history:
            messages = history["messages"]
            total_messages = len(messages)
            
            # Count message types
            user_messages = [m for m in messages if m.get("role") == "user"]
            assistant_messages = [m for m in messages if m.get("role") == "assistant"]
            
            print(f"\n📊 Final Conversation Statistics:")
            print(f"  Total Messages: {total_messages}")
            print(f"  User Messages: {len(user_messages)}")
            print(f"  Assistant Messages: {len(assistant_messages)}")
            print(f"  Conversation ID: {self.conversation_id}")
            
            # We expect roughly equal user and assistant messages
            if len(user_messages) > 0 and len(assistant_messages) > 0:
                self.log_test("Final state", True, f"Complete conversation with {total_messages} messages")
                return True
            else:
                self.log_test("Final state", False, "Conversation missing user or assistant messages")
                return False
        else:
            self.log_test("Final state", False, "No messages in final history")
            return False
            
    async def run_all_tests(self):
        """Run all conversation tests"""
        print("🚀 Starting Text Query Conversation Tests")
        print("=" * 60)
        
        try:
            # Test sequence
            await self.test_new_conversation_creation()
            await self.test_conversation_persistence()
            await self.test_conversation_continuation()
            await self.test_updated_conversation_history()
            await self.test_conversation_context_usage()
            await self.test_multiple_conversation_flow()
            await self.test_final_conversation_state()
            
            # Print summary
            print("\n" + "=" * 60)
            print("📋 TEST SUMMARY")
            print("=" * 60)
            
            passed = sum(1 for result in self.test_results if result["success"])
            total = len(self.test_results)
            
            print(f"Tests Passed: {passed}/{total}")
            print(f"Success Rate: {(passed/total)*100:.1f}%")
            
            if self.conversation_id:
                print(f"Test Conversation ID: {self.conversation_id}")
                
            print("\nDetailed Results:")
            for result in self.test_results:
                status = "✅" if result["success"] else "❌"
                print(f"  {status} {result['test']}")
                if result["details"]:
                    print(f"     {result['details']}")
                    
        except Exception as e:
            print(f"❌ Test suite failed: {str(e)}")
            
        finally:
            await self.close()

async def main():
    """Main test execution"""
    print("🔧 Text Query Conversation Test Suite")
    print("Testing conversation creation, persistence, and history functionality")
    print(f"Target: {BASE_URL}/api/v1/business-ai/text-query")
    print()
    
    # Check if server is running
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/health")
            if response.status_code == 200:
                print("✅ Server is running")
            else:
                print(f"⚠️  Server responded with status {response.status_code}")
    except Exception as e:
        print(f"❌ Cannot connect to server: {str(e)}")
        print("Make sure the FastAPI server is running with: uvicorn app.main:app --reload --port 8001")
        return
        
    # Run tests
    tester = ConversationTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())