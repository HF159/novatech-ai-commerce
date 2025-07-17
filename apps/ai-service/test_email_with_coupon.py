#!/usr/bin/env python3
"""
Test script to verify email sending with coupon creation is working
"""
import asyncio
import httpx
import json
from datetime import datetime

BASE_URL = "http://localhost:8002"
ADMIN_TOKEN = "28|LbllJ4DGPasZnwq9MfhI6zAaTllkJBx15eGxrbfQdd51d5fc"

async def test_email_with_coupon():
    """Test that email sending with coupon creation works"""
    
    print("TESTING: Email + Coupon Creation Fix")
    print("=" * 50)
    
    # Test data - simulating a customer inquiry response
    test_data = {
        "customer_emails": ["john@example.com"],
        "message_template": "Thank you for your inquiry about our products! Here's a special discount just for you.",
        "subject": "Special Discount for You!",
        "discount_percent": 15.0,
        "admin_token": ADMIN_TOKEN
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            print(f"Calling FastAPI business AI service...")
            print(f"URL: {BASE_URL}/api/v1/business/send-customer-coupons")
            print(f"Data: {json.dumps(test_data, indent=2)}")
            
            response = await client.post(
                f"{BASE_URL}/api/v1/business/send-customer-coupons",
                json=test_data,
                headers={
                    "Authorization": f"Bearer {ADMIN_TOKEN}",
                    "Content-Type": "application/json"
                }
            )
            
            print(f"Response Status: {response.status_code}")
            print(f"Response Headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"Response: {json.dumps(result, indent=2)}")
                
                if result.get("success"):
                    print(f"Result: SUCCESS")
                    sent_emails = result.get('sent_emails', [])
                    for email in sent_emails:
                        if email.get('sent'):
                            print(f"  OK Email sent: {email.get('email')}")
                            print(f"  OK Subject: {email.get('subject')}")
                            if email.get('coupon_created'):
                                coupon = email.get('coupon_created')
                                print(f"  OK Coupon created: {coupon.get('code')}")
                                print(f"  OK Discount: {coupon.get('discount_amount')}% ({coupon.get('discount_type')})")
                        else:
                            print(f"  ERROR Email failed: {email.get('error')}")
                else:
                    print(f"Result: FAILED")
                    print(f"Error: {result.get('error')}")
                    
            else:
                print(f"HTTP Error: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"Error Response: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"Error Text: {response.text}")
                    
        except Exception as e:
            print(f"Request failed: {str(e)}")

async def test_direct_laravel_email():
    """Test direct Laravel API call for comparison"""
    
    print("\nTESTING: Direct Laravel Email API")
    print("=" * 50)
    
    test_data = {
        "user_id": 1,
        "user_email": "john@example.com", 
        "subject": "Thank you for your inquiry!",
        "message": "Hi John! Thanks for reaching out. Here's a special discount for you!",
        "include_coupon": True,
        "coupon_discount": 15.0,
        "coupon_type": "percentage"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            print(f"Calling Laravel directly...")
            print(f"URL: http://localhost:8000/api/admin/send-email-to-user")
            print(f"Data: {json.dumps(test_data, indent=2)}")
            
            response = await client.post(
                "http://localhost:8000/api/admin/send-email-to-user",
                json=test_data,
                headers={
                    "Authorization": f"Bearer {ADMIN_TOKEN}",
                    "Content-Type": "application/json"
                }
            )
            
            print(f"Status: {response.status_code}")
            if response.status_code in [200, 201]:
                result = response.json()
                print(f"Success: {json.dumps(result, indent=2)}")
            else:
                print(f"Error: {response.text}")
                
        except Exception as e:
            print(f"Direct Laravel test failed: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_email_with_coupon())
    asyncio.run(test_direct_laravel_email())