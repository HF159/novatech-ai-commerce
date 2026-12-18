#!/usr/bin/env python3
"""
Test script to verify AI-powered email with coupon creation via business AI
"""
import asyncio
import httpx
import json

BASE_URL = "http://localhost:8002"
ADMIN_TOKEN = "28|LbllJ4DGPasZnwq9MfhI6zAaTllkJBx15eGxrbfQdd51d5fc"

async def test_ai_business_query():
    """Test AI business query that should trigger email + coupon creation"""
    
    print("TESTING: AI Business Query for Email + Coupon")
    print("=" * 50)
    
    # Test data - simulating a business owner asking AI to send coupons
    test_data = {
        "query": "Send personalized coupon emails to john@example.com with 15% discount for inquiry follow-up",
        "context": {
            "user_role": "admin",
            "action_type": "marketing_outreach"
        }
    }
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            print(f"Sending AI query...")
            print(f"URL: {BASE_URL}/api/v1/business/ai-query")
            print(f"Query: {test_data['query']}")
            
            response = await client.post(
                f"{BASE_URL}/api/v1/business/ai-query",
                json=test_data,
                headers={
                    "Authorization": f"Bearer {ADMIN_TOKEN}",
                    "Content-Type": "application/json"
                }
            )
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"AI Response: {json.dumps(result, indent=2)}")
            else:
                print(f"Error: {response.text}")
                
        except Exception as e:
            print(f"Request failed: {str(e)}")

async def test_voice_business_ai():
    """Test voice business AI which might have marketing functions"""
    
    print("\nTESTING: Voice Business AI Marketing")
    print("=" * 50)
    
    test_data = {
        "audio_data": None,  # We'll use text input
        "text_input": "Create and send coupon emails to john@example.com with 15% discount",
        "query_type": "marketing_action"
    }
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            print(f"Calling voice business AI...")
            print(f"URL: {BASE_URL}/api/v1/voice/business-query")
            print(f"Text: {test_data['text_input']}")
            
            response = await client.post(
                f"{BASE_URL}/api/v1/voice/business-query",
                json=test_data,
                headers={
                    "Authorization": f"Bearer {ADMIN_TOKEN}",
                    "Content-Type": "application/json"
                }
            )
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"Voice AI Response: {json.dumps(result, indent=2)}")
            else:
                print(f"Error: {response.text}")
                
        except Exception as e:
            print(f"Voice AI request failed: {str(e)}")

async def test_direct_laravel_with_valid_user():
    """Test direct Laravel API with a valid user"""
    
    print("\nTESTING: Direct Laravel with Valid User")
    print("=" * 50)
    
    # First get a valid user
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            # Get user list to find a valid user_id and email
            users_response = await client.get(
                "http://localhost:8000/api/admin/users",
                headers={"Authorization": f"Bearer {ADMIN_TOKEN}"}
            )
            
            if users_response.status_code == 200:
                users_data = users_response.json()
                users = users_data.get("data", [])
                if users:
                    valid_user = users[0]  # Use first user
                    user_id = valid_user.get("id")
                    user_email = valid_user.get("email")
                    
                    print(f"Using valid user: ID={user_id}, Email={user_email}")
                    
                    # Now test email sending
                    email_data = {
                        "user_id": user_id,
                        "user_email": user_email,
                        "subject": "Special Discount Just for You!",
                        "message": "Thank you for being a valued customer. Here's a special discount!",
                        "include_coupon": True,
                        "coupon_discount": 15.0,
                        "coupon_type": "percentage"
                    }
                    
                    email_response = await client.post(
                        "http://localhost:8000/api/admin/send-email-to-user",
                        json=email_data,
                        headers={
                            "Authorization": f"Bearer {ADMIN_TOKEN}",
                            "Content-Type": "application/json"
                        }
                    )
                    
                    print(f"Email Status: {email_response.status_code}")
                    if email_response.status_code in [200, 201]:
                        result = email_response.json()
                        print(f"SUCCESS: {json.dumps(result, indent=2)}")
                    else:
                        print(f"Email Error: {email_response.text}")
                else:
                    print("No users found in database")
            else:
                print(f"Failed to get users: {users_response.status_code} - {users_response.text}")
                
        except Exception as e:
            print(f"Direct Laravel test failed: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_direct_laravel_with_valid_user())
    # Note: The AI endpoints might not exist yet, so we'll test Laravel directly first