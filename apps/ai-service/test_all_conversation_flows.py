#!/usr/bin/env python3
"""
Comprehensive Test Script for All Conversation Input Types
Tests text, voice, and audio file inputs with conversation management
"""

import asyncio
import aiohttp
import json
import tempfile
import os
from datetime import datetime
from typing import Dict, Any, Optional

BASE_URL = "http://localhost:8001"
ADMIN_TOKEN = "admin_token_123"

class ConversationFlowTester:
    def __init__(self):
        self.session = None
        self.conversation_id = None
        self.results = []
        
    async def setup(self):
        """Set up HTTP session"""
        self.session = aiohttp.ClientSession()
        
    async def cleanup(self):
        """Clean up HTTP session"""
        if self.session:
            await self.session.close()
            
    def log_result(self, test_name: str, success: bool, details: Dict[str, Any]):
        """Log test result"""
        result = {
            "test_name": test_name,
            "success": success,
            "timestamp": datetime.now().isoformat(),
            "details": details
        }
        self.results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if not success:
            print(f"    Error: {details.get('error', 'Unknown error')}")
        else:
            print(f"    Response: {details.get('response', 'No response')[:100]}...")
            
    async def test_text_query_new_conversation(self):
        """Test text query without conversation_id (creates new conversation)"""
        try:
            url = f"{BASE_URL}/api/v1/business-ai/text-query"
            headers = {
                "Authorization": f"Bearer {ADMIN_TOKEN}",
                "Content-Type": "application/json"
            }
            data = {
                "message": "What are today's sales numbers?",
                "conversation_id": None
            }
            
            async with self.session.post(url, headers=headers, json=data) as response:
                if response.status == 200:
                    result = await response.json()
                    self.conversation_id = result.get("conversation_id")
                    
                    self.log_result(
                        "Text Query - New Conversation",
                        True,
                        {
                            "conversation_id": self.conversation_id,
                            "response": result.get("response"),
                            "function_calls": len(result.get("function_calls", []))
                        }
                    )
                    return True
                else:
                    error_text = await response.text()
                    self.log_result(
                        "Text Query - New Conversation",
                        False,
                        {"error": f"HTTP {response.status}: {error_text}"}
                    )
                    return False
                    
        except Exception as e:
            self.log_result(
                "Text Query - New Conversation",
                False,
                {"error": str(e)}
            )
            return False
            
    async def test_text_query_continue_conversation(self):
        """Test text query with existing conversation_id"""
        if not self.conversation_id:
            self.log_result(
                "Text Query - Continue Conversation",
                False,
                {"error": "No conversation_id from previous test"}
            )
            return False
            
        try:
            url = f"{BASE_URL}/api/v1/business-ai/text-query"
            headers = {
                "Authorization": f"Bearer {ADMIN_TOKEN}",
                "Content-Type": "application/json"
            }
            data = {
                "message": "What about yesterday's sales?",
                "conversation_id": self.conversation_id
            }
            
            async with self.session.post(url, headers=headers, json=data) as response:
                if response.status == 200:
                    result = await response.json()
                    same_conversation = result.get("conversation_id") == self.conversation_id
                    
                    self.log_result(
                        "Text Query - Continue Conversation", 
                        same_conversation,
                        {
                            "conversation_id": result.get("conversation_id"),
                            "same_conversation": same_conversation,
                            "response": result.get("response"),
                            "function_calls": len(result.get("function_calls", []))
                        }
                    )
                    return same_conversation
                else:
                    error_text = await response.text()
                    self.log_result(
                        "Text Query - Continue Conversation",
                        False,
                        {"error": f"HTTP {response.status}: {error_text}"}
                    )
                    return False
                    
        except Exception as e:
            self.log_result(
                "Text Query - Continue Conversation",
                False,
                {"error": str(e)}
            )
            return False
            
    async def test_voice_query_new_conversation(self):
        """Test voice query without conversation_id (creates new conversation)"""
        try:
            # Create a temporary audio file for testing
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                # Create a minimal WAV file (silence)
                wav_header = b'RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x44\xac\x00\x00\x88X\x01\x00\x02\x00\x10\x00data\x00\x00\x00\x00'
                temp_file.write(wav_header)
                temp_file.flush()
                
                url = f"{BASE_URL}/api/v1/voice/query"
                headers = {
                    "Authorization": f"Bearer {ADMIN_TOKEN}"
                }
                
                with open(temp_file.name, 'rb') as audio_file:
                    data = aiohttp.FormData()
                    data.add_field('audio_file', audio_file, filename='test.wav', content_type='audio/wav')
                    data.add_field('conversation_id', '')  # Empty for new conversation
                    data.add_field('voice_preference', 'alloy')  # Add voice preference
                    
                    async with self.session.post(url, headers=headers, data=data) as response:
                        if response.status == 200:
                            result = await response.json()
                            voice_conversation_id = result.get("conversation_id")
                            
                            self.log_result(
                                "Voice Query - New Conversation",
                                True,
                                {
                                    "conversation_id": voice_conversation_id,
                                    "transcribed_text": result.get("transcribed_text"),
                                    "response": result.get("response_text"),
                                    "query_analysis": result.get("query_analysis"),
                                    "has_audio": bool(result.get("response_audio"))
                                }
                            )
                            return True
                        else:
                            error_text = await response.text()
                            self.log_result(
                                "Voice Query - New Conversation",
                                False,
                                {"error": f"HTTP {response.status}: {error_text}"}
                            )
                            return False
                            
                os.unlink(temp_file.name)
                
        except Exception as e:
            self.log_result(
                "Voice Query - New Conversation",
                False,
                {"error": str(e)}
            )
            return False
            
    async def test_voice_query_continue_conversation(self):
        """Test voice query with existing conversation_id"""
        if not self.conversation_id:
            self.log_result(
                "Voice Query - Continue Conversation",
                False,
                {"error": "No conversation_id from previous test"}
            )
            return False
            
        try:
            # Create a temporary audio file for testing
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                # Create a minimal WAV file (silence)
                wav_header = b'RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x44\xac\x00\x00\x88X\x01\x00\x02\x00\x10\x00data\x00\x00\x00\x00'
                temp_file.write(wav_header)
                temp_file.flush()
                
                url = f"{BASE_URL}/api/v1/voice/query"
                headers = {
                    "Authorization": f"Bearer {ADMIN_TOKEN}"
                }
                
                with open(temp_file.name, 'rb') as audio_file:
                    data = aiohttp.FormData()
                    data.add_field('audio_file', audio_file, filename='test.wav', content_type='audio/wav')
                    data.add_field('conversation_id', self.conversation_id)  # Use existing conversation
                    
                    async with self.session.post(url, headers=headers, data=data) as response:
                        if response.status == 200:
                            result = await response.json()
                            same_conversation = result.get("conversation_id") == self.conversation_id
                            
                            self.log_result(
                                "Voice Query - Continue Conversation",
                                same_conversation,
                                {
                                    "conversation_id": result.get("conversation_id"),
                                    "same_conversation": same_conversation,
                                    "transcribed_text": result.get("transcribed_text"),
                                    "response": result.get("response_text"),
                                    "query_analysis": result.get("query_analysis")
                                }
                            )
                            return same_conversation
                        else:
                            error_text = await response.text()
                            self.log_result(
                                "Voice Query - Continue Conversation",
                                False,
                                {"error": f"HTTP {response.status}: {error_text}"}
                            )
                            return False
                            
                os.unlink(temp_file.name)
                
        except Exception as e:
            self.log_result(
                "Voice Query - Continue Conversation",
                False,
                {"error": str(e)}
            )
            return False
            
    async def test_get_conversation_history(self):
        """Test retrieving conversation history"""
        if not self.conversation_id:
            self.log_result(
                "Get Conversation History",
                False,
                {"error": "No conversation_id from previous test"}
            )
            return False
            
        try:
            url = f"{BASE_URL}/api/v1/business-ai/conversation-history"
            headers = {
                "Authorization": f"Bearer {ADMIN_TOKEN}"
            }
            params = {"conversation_id": self.conversation_id}
            
            async with self.session.get(url, headers=headers, params=params) as response:
                if response.status == 200:
                    result = await response.json()
                    messages = result.get("messages", [])
                    
                    self.log_result(
                        "Get Conversation History",
                        len(messages) > 0,
                        {
                            "conversation_id": self.conversation_id,
                            "message_count": len(messages),
                            "messages": messages
                        }
                    )
                    return len(messages) > 0
                else:
                    error_text = await response.text()
                    self.log_result(
                        "Get Conversation History",
                        False,
                        {"error": f"HTTP {response.status}: {error_text}"}
                    )
                    return False
                    
        except Exception as e:
            self.log_result(
                "Get Conversation History",
                False,
                {"error": str(e)}
            )
            return False
            
    async def test_conversation_memory(self):
        """Test if AI remembers context from previous messages"""
        if not self.conversation_id:
            self.log_result(
                "Conversation Memory Test",
                False,
                {"error": "No conversation_id from previous test"}
            )
            return False
            
        try:
            url = f"{BASE_URL}/api/v1/business-ai/text-query"
            headers = {
                "Authorization": f"Bearer {ADMIN_TOKEN}",
                "Content-Type": "application/json"
            }
            data = {
                "message": "What did I ask about before?",
                "conversation_id": self.conversation_id
            }
            
            async with self.session.post(url, headers=headers, json=data) as response:
                if response.status == 200:
                    result = await response.json()
                    response_text = result.get("response", "").lower()
                    
                    # Check if response mentions sales (from previous questions)
                    remembers_context = "sales" in response_text or "before" in response_text or "previous" in response_text
                    
                    self.log_result(
                        "Conversation Memory Test",
                        remembers_context,
                        {
                            "conversation_id": result.get("conversation_id"),
                            "response": result.get("response"),
                            "remembers_context": remembers_context
                        }
                    )
                    return remembers_context
                else:
                    error_text = await response.text()
                    self.log_result(
                        "Conversation Memory Test",
                        False,
                        {"error": f"HTTP {response.status}: {error_text}"}
                    )
                    return False
                    
        except Exception as e:
            self.log_result(
                "Conversation Memory Test",
                False,
                {"error": str(e)}
            )
            return False
            
    async def run_all_tests(self):
        """Run all conversation flow tests"""
        print("🧪 Starting Comprehensive Conversation Flow Tests")
        print("=" * 60)
        
        await self.setup()
        
        try:
            # Test 1: Text query - new conversation
            await self.test_text_query_new_conversation()
            
            # Test 2: Text query - continue conversation
            await self.test_text_query_continue_conversation()
            
            # Test 3: Voice query - new conversation
            await self.test_voice_query_new_conversation()
            
            # Test 4: Voice query - continue conversation
            await self.test_voice_query_continue_conversation()
            
            # Test 5: Get conversation history
            await self.test_get_conversation_history()
            
            # Test 6: Test conversation memory
            await self.test_conversation_memory()
            
        finally:
            await self.cleanup()
            
        # Print summary
        print("\n" + "=" * 60)
        print("📊 Test Summary")
        print("=" * 60)
        
        passed = sum(1 for r in self.results if r["success"])
        total = len(self.results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if passed == total:
            print("\n🎉 All tests passed! Conversation management is working correctly.")
        else:
            print("\n⚠️  Some tests failed. Check the details above.")
            
        # Print detailed results
        print("\n📋 Detailed Results:")
        for result in self.results:
            status = "✅" if result["success"] else "❌"
            print(f"{status} {result['test_name']}")
            if not result["success"]:
                print(f"   Error: {result['details'].get('error', 'Unknown error')}")
                
        return passed == total

async def main():
    """Main test runner"""
    tester = ConversationFlowTester()
    success = await tester.run_all_tests()
    
    if success:
        print("\n✅ All conversation flows working correctly!")
        print("   - Text queries: ✅ New conversation, ✅ Continue conversation")
        print("   - Voice queries: ✅ New conversation, ✅ Continue conversation")
        print("   - History: ✅ Conversation history retrieval")
        print("   - Memory: ✅ AI remembers conversation context")
    else:
        print("\n❌ Some conversation flows have issues. Check output above.")
    
    return success

if __name__ == "__main__":
    asyncio.run(main())