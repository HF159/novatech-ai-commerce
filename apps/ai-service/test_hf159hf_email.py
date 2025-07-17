#!/usr/bin/env python3
"""
Test script to verify coupon creation and email sending to hf159hf@gmail.com
"""

import asyncio
import httpx
import json
from datetime import datetime

BASE_URL = "http://localhost:8002"
LARAVEL_URL = "http://localhost:8000"
ADMIN_TOKEN = "28|LbllJ4DGPasZnwq9MfhI6zAaTllkJBx15eGxrbfQdd51d5fc"
TEST_EMAIL = "hf159hf@gmail.com"

async def test_hf159hf_functionality():
    """Test all functionality with hf159hf@gmail.com"""
    
    print(f"TESTING: Email and Coupon Functionality for {TEST_EMAIL}")
    print("=" * 70)
    
    # Test 1: Create coupon and send email via AI
    print(f"\n1. Testing AI coupon creation and email sending to {TEST_EMAIL}...")
    
    ai_headers = {
        "Authorization": f"Bearer {ADMIN_TOKEN}",
        "Content-Type": "application/json"
    }
    
    ai_message = {
        "message": f"Create a 25% discount coupon for {TEST_EMAIL} and send them a personalized email about this special offer",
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
                print(f"Response excerpt: {data['response'][:200]}...")
                
                # Check function calls
                function_calls = data.get('function_calls', [])
                print(f"Function calls made: {len(function_calls)}")
                
                coupon_created = False
                email_sent = False
                
                for i, call in enumerate(function_calls):
                    print(f"\n  Function call {i+1}: {call.get('name')}")
                    
                    if call.get('name') == 'create_personalized_coupons':
                        result = call.get('result', {})
                        print(f"    Coupon Creation:")
                        print(f"      Success: {result.get('success')}")
                        print(f"      Total requested: {result.get('total_requested')}")
                        print(f"      Successfully created: {result.get('successfully_created')}")
                        print(f"      Failed count: {result.get('failed_count')}")
                        
                        for coupon in result.get('created_coupons', []):
                            if coupon.get('created'):
                                print(f"      ✅ Created: {coupon.get('coupon_code')} for {coupon.get('email')}")
                                coupon_created = True
                            else:
                                print(f"      ❌ Failed: {coupon.get('error')} for {coupon.get('email')}")
                    
                    elif call.get('name') == 'send_coupon_emails':
                        result = call.get('result', {})
                        print(f"    Email Sending:")
                        print(f"      Success: {result.get('success')}")
                        print(f"      Total requested: {result.get('total_requested')}")
                        print(f"      Successfully sent: {result.get('successfully_sent')}")
                        print(f"      Failed count: {result.get('failed_count')}")
                        
                        for email in result.get('sent_emails', []):
                            if email.get('sent'):
                                print(f"      ✅ Email sent to: {email.get('email')}")
                                email_sent = True
                            else:
                                print(f"      ❌ Email failed to: {email.get('email')}: {email.get('error')}")
                
                print(f"\n  Overall Results:")
                print(f"    Coupon Created: {'✅' if coupon_created else '❌'}")
                print(f"    Email Sent: {'✅' if email_sent else '❌'}")
                    
            else:
                print(f"ERROR: AI query failed: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to process AI query: {str(e)}")
    
    # Test 2: Send custom email to hf159hf@gmail.com
    print(f"\n2. Testing custom email sending to {TEST_EMAIL}...")
    
    custom_message = {
        "message": f"Send a custom email to {TEST_EMAIL} with subject 'Welcome to Our Premium Service' and message 'Dear customer, thank you for joining our premium service. You now have access to exclusive features and priority support. Best regards, The Team'",
        "conversation_id": None
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/business-ai/text-query",
                headers=ai_headers,
                json=custom_message
            )
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"SUCCESS: Custom email query processed")
                print(f"Response excerpt: {data['response'][:200]}...")
                
                # Check function calls
                function_calls = data.get('function_calls', [])
                for call in function_calls:
                    if call.get('name') == 'send_custom_email':
                        result = call.get('result', {})
                        print(f"    Custom Email Result:")
                        print(f"      Success: {result.get('success')}")
                        print(f"      Message: {result.get('message')}")
                        
                        if result.get('success'):
                            data_info = result.get('data', {})
                            print(f"      To: {data_info.get('to_email')}")
                            print(f"      Subject: {data_info.get('subject')}")
                            print(f"      From: {data_info.get('from_name', 'Default')}")
                        else:
                            print(f"      Error: {result.get('error')}")
                    
            else:
                print(f"ERROR: Custom email query failed: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to process custom email query: {str(e)}")
    
    # Test 3: Direct Laravel custom email
    print(f"\n3. Testing direct Laravel custom email to {TEST_EMAIL}...")
    
    headers = {
        "Authorization": f"Bearer {ADMIN_TOKEN}",
        "Content-Type": "application/json"
    }
    
    email_data = {
        "to_email": TEST_EMAIL,
        "to_name": "Valued Customer",
        "subject": "Direct Test Email",
        "message": "This is a direct test email from the Laravel API to verify functionality.",
        "from_name": "Test System"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{LARAVEL_URL}/api/admin/send-custom-email",
                headers=headers,
                json=email_data
            )
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"SUCCESS: Direct email sent")
                print(f"Response: {json.dumps(data, indent=2)}")
            else:
                print(f"ERROR: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to send direct email: {str(e)}")
    
    print(f"\n" + "=" * 70)
    print(f"Test Completed for {TEST_EMAIL}")
    print("=" * 70)
    
    return True

if __name__ == "__main__":
    asyncio.run(test_hf159hf_functionality())