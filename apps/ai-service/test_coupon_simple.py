#!/usr/bin/env python3
"""
Simple test for coupon creation to hf159hf@gmail.com
"""

import asyncio
import httpx
import json

BASE_URL = "http://localhost:8002"
ADMIN_TOKEN = "28|LbllJ4DGPasZnwq9MfhI6zAaTllkJBx15eGxrbfQdd51d5fc"
TEST_EMAIL = "hf159hf@gmail.com"

async def test_simple_coupon():
    """Test simple coupon creation"""
    
    print(f"TESTING: Simple Coupon Creation for {TEST_EMAIL}")
    print("=" * 50)
    
    ai_headers = {
        "Authorization": f"Bearer {ADMIN_TOKEN}",
        "Content-Type": "application/json"
    }
    
    ai_message = {
        "message": f"Create a 15% discount coupon for {TEST_EMAIL}",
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
                
                for call in function_calls:
                    if call.get('name') == 'create_personalized_coupons':
                        result = call.get('result', {})
                        print(f"Coupon creation result:")
                        print(f"  Success: {result.get('success')}")
                        print(f"  Created: {result.get('successfully_created')}")
                        print(f"  Failed: {result.get('failed_count')}")
                        
                        for coupon in result.get('created_coupons', []):
                            if coupon.get('created'):
                                print(f"  ✅ Created: {coupon.get('coupon_code')} for {coupon.get('email')}")
                            else:
                                print(f"  ❌ Failed: {coupon.get('error')} for {coupon.get('email')}")
                                
            else:
                print(f"ERROR: Query failed: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to process query: {str(e)}")
    
    print("\n" + "=" * 50)
    print("Simple Coupon Test Completed")
    print("=" * 50)

if __name__ == "__main__":
    asyncio.run(test_simple_coupon())