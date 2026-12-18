#!/usr/bin/env python3
"""
Test script to verify coupon creation with fixed authentication
"""

import asyncio
import httpx
import json
from datetime import datetime

BASE_URL = "http://localhost:8002"
LARAVEL_URL = "http://localhost:8000"
ADMIN_TOKEN = "28|LbllJ4DGPasZnwq9MfhI6zAaTllkJBx15eGxrbfQdd51d5fc"

async def test_coupon_creation():
    """Test coupon creation functionality"""
    
    print("TESTING: Coupon Creation with Authentication Fix")
    print("=" * 60)
    
    # Test 1: Direct Laravel coupon creation
    print("\n1. Testing direct Laravel coupon creation...")
    
    headers = {
        "Authorization": f"Bearer {ADMIN_TOKEN}",
        "Content-Type": "application/json"
    }
    
    coupon_data = {
        "discount_amount": 25,
        "discount_type": "percentage",
        "expires_in_hours": 24,
        "description": "Test coupon from AI system"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{LARAVEL_URL}/api/admin/coupons/quick-create",
                headers=headers,
                json=coupon_data
            )
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200 or response.status_code == 201:
                data = response.json()
                print(f"SUCCESS: Coupon created successfully")
                print(f"Response: {json.dumps(data, indent=2)}")
                
                coupon = data.get("coupon", {})
                if coupon:
                    print(f"Coupon Code: {coupon.get('code')}")
                    print(f"Discount: {coupon.get('discount_amount')}% {coupon.get('discount_type')}")
                    print(f"Expires: {coupon.get('expires_at')}")
            else:
                print(f"ERROR: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to create coupon: {str(e)}")
    
    # Test 2: AI Assistant coupon creation
    print("\n2. Testing AI assistant coupon creation...")
    
    ai_headers = {
        "Authorization": f"Bearer {ADMIN_TOKEN}",
        "Content-Type": "application/json"
    }
    
    ai_message = {
        "message": "Create a 20% discount coupon for customer alimakki7270@gmail.com and send them an email about it",
        "conversation_id": None
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/business-ai/text-query",
                headers=ai_headers,
                json=ai_message
            )
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"SUCCESS: AI query processed")
                print(f"Response: {data['response'][:300]}...")
                
                # Check function calls
                function_calls = data.get('function_calls', [])
                print(f"Function calls made: {len(function_calls)}")
                
                for i, call in enumerate(function_calls):
                    print(f"\nFunction call {i+1}:")
                    print(f"  Name: {call.get('name')}")
                    
                    if call.get('name') == 'create_personalized_coupons':
                        result = call.get('result', {})
                        print(f"  Success: {result.get('success')}")
                        print(f"  Total requested: {result.get('total_requested')}")
                        print(f"  Successfully created: {result.get('successfully_created')}")
                        print(f"  Failed count: {result.get('failed_count')}")
                        
                        for coupon in result.get('created_coupons', []):
                            if coupon.get('created'):
                                print(f"    OK Coupon: {coupon.get('coupon_code')} for {coupon.get('email')}")
                            else:
                                print(f"    ERROR Coupon failed for {coupon.get('email')}: {coupon.get('error')}")
                    
                    elif call.get('name') == 'send_coupon_emails':
                        result = call.get('result', {})
                        print(f"  Success: {result.get('success')}")
                        print(f"  Emails sent: {result.get('successfully_sent')}")
                        print(f"  Emails failed: {result.get('failed_count')}")
                    
            else:
                print(f"ERROR: AI query failed: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to process AI query: {str(e)}")
    
    # Test 3: Simple coupon creation only
    print("\n3. Testing simple coupon creation only...")
    
    simple_message = {
        "message": "Create a 15% discount coupon for test@example.com",
        "conversation_id": None
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/business-ai/text-query",
                headers=ai_headers,
                json=simple_message
            )
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"SUCCESS: AI query processed")
                print(f"Response: {data['response'][:200]}...")
                
                # Check function calls
                function_calls = data.get('function_calls', [])
                for call in function_calls:
                    if call.get('name') == 'create_personalized_coupons':
                        result = call.get('result', {})
                        print(f"Coupon creation result:")
                        print(f"  Success: {result.get('success')}")
                        print(f"  Created: {result.get('successfully_created')}")
                        print(f"  Failed: {result.get('failed_count')}")
                        
                        for coupon in result.get('created_coupons', []):
                            if coupon.get('created'):
                                print(f"  ✅ Created: {coupon.get('coupon_code')}")
                            else:
                                print(f"  ❌ Failed: {coupon.get('error')}")
                                
            else:
                print(f"ERROR: Simple query failed: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to process simple query: {str(e)}")
    
    print("\n" + "=" * 60)
    print("Coupon Creation Test Completed")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    asyncio.run(test_coupon_creation())