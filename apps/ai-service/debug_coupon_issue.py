#!/usr/bin/env python3
"""
Debug script to identify the exact coupon mismatch issue
"""
import asyncio
import httpx
import json

BASE_URL = "http://localhost:8002"
ADMIN_TOKEN = "38|TbHIXE1sQjmtalyMTIWmPKkvonzEsmc6SDeGk1vYc8a9cb2c"

async def debug_coupon_mismatch():
    """Debug the coupon code mismatch issue"""
    
    print("DEBUG: Coupon Mismatch Issue")
    print("=" * 50)
    
    # Simple coupon creation request
    test_data = {
        "message": "Create one 20% coupon for debug@test.com",
        "admin_token": ADMIN_TOKEN
    }
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        print("Step 1: Sending coupon creation request...")
        print(f"Message: {test_data['message']}")
        
        response = await client.post(
            f"{BASE_URL}/api/v1/business-ai/text-query",
            json=test_data,
            headers={
                "Authorization": f"Bearer {ADMIN_TOKEN}",
                "Content-Type": "application/json"
            }
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            
            # Extract coupon code from AI response
            function_calls = result.get("function_calls", [])
            ai_response = result.get("response", "")
            
            print(f"\nStep 2: Analyzing AI response...")
            print(f"Number of function calls: {len(function_calls)}")
            
            for i, call in enumerate(function_calls):
                if call.get("name") == "create_personalized_coupons":
                    print(f"\nFunction Call {i+1}: {call.get('name')}")
                    print(f"Arguments: {json.dumps(call.get('arguments'), indent=2)}")
                    
                    call_result = call.get("result", {})
                    print(f"Call Result: {json.dumps(call_result, indent=2)}")
                    
                    created_coupons = call_result.get("created_coupons", [])
                    for coupon in created_coupons:
                        ai_coupon_code = coupon.get("coupon_code")
                        print(f"\nStep 3: AI says it created coupon: {ai_coupon_code}")
                        
                        # Now test if this coupon actually exists
                        await test_coupon_exists(client, ai_coupon_code)
            
            # Also extract from response text
            import re
            coupon_codes_in_text = re.findall(r'[A-Z0-9]{6,12}', ai_response)
            print(f"\nStep 4: Coupon codes found in AI response text: {coupon_codes_in_text}")
            
        else:
            print(f"ERROR: {response.text}")

async def test_coupon_exists(client, coupon_code):
    """Test if a coupon code actually exists in Laravel"""
    
    print(f"Step 3.1: Testing if coupon {coupon_code} exists...")
    
    try:
        # Test validation endpoint
        response = await client.get(
            f"http://localhost:8000/api/coupons/{coupon_code}/validate",
            headers={"Authorization": f"Bearer {ADMIN_TOKEN}"}
        )
        
        print(f"Validation response: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            actual_code = data.get("coupon", {}).get("code")
            print(f"SUCCESS: Coupon exists with code: {actual_code}")
        elif response.status_code == 404:
            print(f"PROBLEM: Coupon {coupon_code} NOT FOUND in Laravel")
            
            # Let's check what coupons DO exist
            await list_recent_coupons(client)
        else:
            print(f"ERROR: {response.text}")
            
    except Exception as e:
        print(f"Test failed: {str(e)}")

async def list_recent_coupons(client):
    """List recent coupons to see what actually exists"""
    
    print("Step 3.2: Checking what coupons actually exist...")
    
    try:
        response = await client.get(
            "http://localhost:8000/api/admin/coupons",
            headers={"Authorization": f"Bearer {ADMIN_TOKEN}"}
        )
        
        if response.status_code == 200:
            data = response.json()
            coupons = data.get("data", [])
            
            print(f"Found {len(coupons)} total coupons in database:")
            
            # Show last 5 coupons
            recent_coupons = coupons[-5:] if len(coupons) >= 5 else coupons
            for coupon in recent_coupons:
                print(f"  - Code: {coupon.get('code')}, Created: {coupon.get('created_at')}, Active: {coupon.get('is_active')}")
        else:
            print(f"Could not list coupons: {response.status_code}")
            
    except Exception as e:
        print(f"Failed to list coupons: {str(e)}")

if __name__ == "__main__":
    asyncio.run(debug_coupon_mismatch())