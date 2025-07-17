#!/usr/bin/env python3
"""
Test script to verify coupon creation is working after the fix
"""

import asyncio
import httpx
import json
from datetime import datetime

BASE_URL = "http://localhost:8002"
ADMIN_TOKEN = "28|LbllJ4DGPasZnwq9MfhI6zAaTllkJBx15eGxrbfQdd51d5fc"

async def test_coupon_creation():
    """Test that coupon creation works after the fix"""
    
    headers = {
        "Authorization": f"Bearer {ADMIN_TOKEN}",
        "Content-Type": "application/json"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        
        print("TESTING: Coupon Creation Fix")
        print("=" * 40)
        
        # Test message that should trigger coupon creation
        print("\n1. Testing coupon creation via AI assistant...")
        
        message = {
            "message": "Create a 20% discount coupon for email hf159hf@gmail.com",
            "conversation_id": None
        }
        
        response = await client.post(
            f"{BASE_URL}/api/v1/business-ai/text-query",
            headers=headers,
            json=message
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS: AI query processed")
            print(f"Response: {data['response'][:200]}...")
            
            # Check if function calls were made
            function_calls = data.get('function_calls', [])
            print(f"Function calls made: {len(function_calls)}")
            
            if function_calls:
                for i, call in enumerate(function_calls):
                    print(f"\nFunction call {i+1}:")
                    print(f"  Name: {call.get('name')}")
                    print(f"  Arguments: {call.get('arguments')}")
                    
                    # Check the result
                    result = call.get('result', {})
                    if result.get('success'):
                        print(f"  Result: SUCCESS")
                        created_coupons = result.get('created_coupons', [])
                        for coupon in created_coupons:
                            if coupon.get('created'):
                                print(f"    OK Coupon created: {coupon.get('coupon_code')}")
                                print(f"    OK Email: {coupon.get('email')}")
                                print(f"    OK Discount: {coupon.get('discount_percent')}%")
                            else:
                                print(f"    ERROR Coupon failed: {coupon.get('error')}")
                    else:
                        print(f"  Result: FAILED")
                        print(f"  Error: {result.get('error')}")
                        
                        # Check individual coupons
                        created_coupons = result.get('created_coupons', [])
                        for coupon in created_coupons:
                            if coupon.get('created'):
                                print(f"    OK Coupon created: {coupon.get('coupon_code')}")
                            else:
                                print(f"    ERROR Coupon failed: {coupon.get('error')}")
                        
                        # Check success/failure counts
                        success_count = result.get('successfully_created', 0)
                        failed_count = result.get('failed_count', 0)
                        print(f"  Summary: {success_count} created, {failed_count} failed")
                        
                        if success_count > 0:
                            print("  PARTIAL SUCCESS: Some coupons were created")
                        else:
                            print("  COMPLETE FAILURE: No coupons were created")
                            
            else:
                print("No function calls made - AI may not have understood the request")
                
        else:
            print(f"ERROR: AI query failed: {response.text}")
            return False
        
        print("\n" + "=" * 40)
        print("Coupon Creation Test Completed")
        
        return True

if __name__ == "__main__":
    asyncio.run(test_coupon_creation())