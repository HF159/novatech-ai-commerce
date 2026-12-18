#!/usr/bin/env python3
"""
Test script to verify that FastAPI now creates working coupon codes
"""
import asyncio
import httpx
import json

BASE_URL = "http://localhost:8002"
ADMIN_TOKEN = "38|TbHIXE1sQjmtalyMTIWmPKkvonzEsmc6SDeGk1vYc8a9cb2c"

async def test_business_ai_coupon_creation():
    """Test that business AI creates working coupons with correct codes"""
    
    print("TESTING: Business AI Coupon Creation Fix")
    print("=" * 60)
    
    # Test data - asking AI to create a coupon
    test_data = {
        "message": "Create a 30% discount coupon for test@example.com that expires in 24 hours",
        "admin_token": ADMIN_TOKEN
    }
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            print(f"Sending AI query to create coupon...")
            print(f"URL: {BASE_URL}/api/v1/business-ai/text-query")
            print(f"Message: {test_data['message']}")
            
            response = await client.post(
                f"{BASE_URL}/api/v1/business-ai/text-query",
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
                
                # Extract coupon code from AI response
                ai_response_text = result.get("response", "")
                print(f"\nAI Response Text: {ai_response_text}")
                
                # Look for coupon code in the response
                import re
                coupon_matches = re.findall(r'[A-Z0-9]{6,12}', ai_response_text)
                if coupon_matches:
                    print(f"Found coupon codes in response: {coupon_matches}")
                    
                    # Test the first coupon code found
                    test_coupon_code = coupon_matches[0]
                    await test_coupon_code_validity(client, test_coupon_code)
                else:
                    print("No coupon code found in AI response")
                    
            else:
                print(f"Error: {response.text}")
                
        except Exception as e:
            print(f"Request failed: {str(e)}")

async def test_coupon_code_validity(client, coupon_code):
    """Test if a coupon code is valid by checking it with Laravel"""
    
    print(f"\n--- Testing Coupon Code: {coupon_code} ---")
    
    try:
        # Test coupon validation endpoint
        validation_response = await client.get(
            f"http://localhost:8000/api/coupons/{coupon_code}/validate",
            headers={"Authorization": f"Bearer {ADMIN_TOKEN}"}
        )
        
        print(f"Validation Status: {validation_response.status_code}")
        
        if validation_response.status_code == 200:
            validation_data = validation_response.json()
            print(f"Coupon is VALID: {json.dumps(validation_data, indent=2)}")
            
            # Extract coupon details
            coupon = validation_data.get("coupon", {})
            print(f"OK Coupon Code: {coupon.get('code')}")
            print(f"OK Discount: {coupon.get('discount_amount')}% ({coupon.get('discount_type')})")
            print(f"OK Expires: {coupon.get('expires_at')}")
            print(f"OK Active: {coupon.get('is_active')}")
            print(f"OK Used: {coupon.get('used_count')}/{coupon.get('usage_limit')}")
            
        elif validation_response.status_code == 404:
            print(f"ERROR Coupon NOT FOUND - This is the problem!")
        elif validation_response.status_code == 400:
            validation_data = validation_response.json()
            print(f"ERROR Coupon INVALID: {validation_data.get('message')}")
        else:
            print(f"ERROR Validation Error: {validation_response.text}")
            
    except Exception as e:
        print(f"Validation test failed: {str(e)}")

async def test_direct_laravel_coupon():
    """Create a coupon directly via Laravel for comparison"""
    
    print(f"\n--- Testing Direct Laravel Coupon Creation ---")
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            coupon_data = {
                "discount_amount": "25",
                "discount_type": "percentage", 
                "expires_in_hours": "24",
                "description": "Direct Laravel test coupon"
            }
            
            response = await client.post(
                "http://localhost:8000/api/admin/coupons/quick-create",
                json=coupon_data,
                headers={
                    "Authorization": f"Bearer {ADMIN_TOKEN}",
                    "Content-Type": "application/json"
                }
            )
            
            print(f"Laravel Status: {response.status_code}")
            
            if response.status_code == 201:
                result = response.json()
                coupon = result.get("coupon", {})
                coupon_code = coupon.get("code")
                
                print(f"OK Laravel Created Coupon: {coupon_code}")
                print(f"Laravel Response: {json.dumps(result, indent=2)}")
                
                # Test this coupon immediately
                await test_coupon_code_validity(client, coupon_code)
                
            else:
                print(f"ERROR Laravel Error: {response.text}")
                
        except Exception as e:
            print(f"Direct Laravel test failed: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_direct_laravel_coupon())
    print("\n" + "="*60)
    asyncio.run(test_business_ai_coupon_creation())