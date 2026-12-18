#!/usr/bin/env python3
"""
Test script to verify voice authentication fix
"""

import asyncio
import httpx
import json
import os
from datetime import datetime

BASE_URL = "http://localhost:8002"
ADMIN_TOKEN = "28|LbllJ4DGPasZnwq9MfhI6zAaTllkJBx15eGxrbfQdd51d5fc"
TEST_EMAIL = "hf159hf@gmail.com"

async def test_voice_authentication():
    """Test voice endpoint with admin token"""
    
    print("TESTING: Voice Endpoint Authentication Fix")
    print("=" * 60)
    
    # Create a simple audio file for testing (mock)
    # In a real scenario, you would use actual audio
    audio_content = b"mock audio content for testing"
    
    # Test 1: Voice query without admin token (should fail)
    print("\n1. Testing voice query WITHOUT admin token...")
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            files = {
                "audio_file": ("test.wav", audio_content, "audio/wav")
            }
            data = {
                "voice_preference": "alloy"
            }
            
            response = await client.post(
                f"{BASE_URL}/api/v1/voice/query",
                files=files,
                data=data
            )
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                print("Response received (should have auth issues in backend)")
                # Check for auth issues in the response
                data = response.json()
                function_calls = data.get("extracted_parameters", {}).get("function_calls", [])
                if function_calls:
                    for call in function_calls:
                        if call.get("name") == "create_personalized_coupons":
                            result = call.get("result", {})
                            if result.get("failed_count", 0) > 0:
                                print("  ❌ Expected auth failure found in function calls")
                            else:
                                print("  ✅ Unexpected success")
            else:
                print(f"Request failed: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"ERROR: {str(e)}")
    
    # Test 2: Voice query WITH admin token (should work)
    print("\n2. Testing voice query WITH admin token...")
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            files = {
                "audio_file": ("test.wav", audio_content, "audio/wav")
            }
            data = {
                "voice_preference": "alloy",
                "admin_token": ADMIN_TOKEN
            }
            
            response = await client.post(
                f"{BASE_URL}/api/v1/voice/query",
                files=files,
                data=data
            )
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ Voice query processed successfully")
                data = response.json()
                
                # Check for successful processing
                if data.get("transcribed_text"):
                    print(f"  Transcribed text: {data.get('transcribed_text')}")
                
                if data.get("response_text"):
                    print(f"  Response text: {data.get('response_text')[:100]}...")
                
                # Check function calls for auth success
                function_calls = data.get("extracted_parameters", {}).get("function_calls", [])
                if function_calls:
                    print(f"  Function calls: {len(function_calls)}")
                    for call in function_calls:
                        if call.get("name") == "create_personalized_coupons":
                            result = call.get("result", {})
                            success_count = result.get("successfully_created", 0)
                            failed_count = result.get("failed_count", 0)
                            print(f"    Coupon creation: {success_count} success, {failed_count} failed")
                            if failed_count == 0:
                                print("    ✅ Authentication working correctly!")
                            else:
                                print("    ❌ Still has authentication issues")
                
            else:
                print(f"Request failed: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"ERROR: {str(e)}")
    
    print("\n" + "=" * 60)
    print("Voice Authentication Test Completed")
    print("=" * 60)
    
    # Provide instructions for Flutter app
    print("\n📱 FLUTTER APP INSTRUCTIONS:")
    print(f"The Flutter app needs to include the admin token in voice requests:")
    print(f"")
    print(f"FormData formData = FormData.fromMap({{")
    print(f"  'audio_file': await MultipartFile.fromFile(audioFile.path),")
    print(f"  'voice_preference': 'alloy',")
    print(f"  'admin_token': '{ADMIN_TOKEN}'  // Add this line")
    print(f"}});")
    print(f"")
    print(f"The admin token should be stored securely in the Flutter app")
    print(f"and passed with every voice request to /api/v1/voice/query")
    
    return True

if __name__ == "__main__":
    asyncio.run(test_voice_authentication())