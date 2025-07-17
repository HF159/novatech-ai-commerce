#!/usr/bin/env python3
"""
Test script to verify email sending functionality
"""

import asyncio
import httpx
import json
from datetime import datetime

BASE_URL = "http://localhost:8002"
LARAVEL_URL = "http://localhost:8000"
ADMIN_TOKEN = "28|LbllJ4DGPasZnwq9MfhI6zAaTllkJBx15eGxrbfQdd51d5fc"

async def test_email_sending():
    """Test email sending functionality"""
    
    print("TESTING: Email Sending Functionality")
    print("=" * 50)
    
    # Test 1: Direct Laravel API call
    print("\n1. Testing direct Laravel email API...")
    
    headers = {
        "Authorization": f"Bearer {ADMIN_TOKEN}",
        "Content-Type": "application/json"
    }
    
    email_data = {
        "to": "test@example.com",
        "subject": "Test Email from AI System",
        "content": "This is a test email to verify the email sending functionality.\n\nBest regards,\nAI Assistant",
        "type": "test"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{LARAVEL_URL}/api/admin/emails",
                headers=headers,
                json=email_data
            )
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"SUCCESS: Email sent successfully")
                print(f"Response: {json.dumps(data, indent=2)}")
            else:
                print(f"ERROR: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to send email: {str(e)}")
    
    # Test 2: AI Assistant email sending
    print("\n2. Testing AI assistant email sending...")
    
    ai_headers = {
        "Authorization": f"Bearer {ADMIN_TOKEN}",
        "Content-Type": "application/json"
    }
    
    ai_message = {
        "message": "Send an email to hf159hf@gmail.com with subject 'AI Test Email' and content 'This email was sent by the AI assistant to test email functionality.'",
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
                print(f"Response: {data['response'][:200]}...")
                
                # Check if function calls were made
                function_calls = data.get('function_calls', [])
                if function_calls:
                    for call in function_calls:
                        if call.get('name') == 'send_coupon_emails':
                            result = call.get('result', {})
                            print(f"\nEmail sending result:")
                            print(f"  Success: {result.get('success')}")
                            print(f"  Total requested: {result.get('total_requested')}")
                            print(f"  Successfully sent: {result.get('successfully_sent')}")
                            print(f"  Failed count: {result.get('failed_count')}")
                            
                            sent_emails = result.get('sent_emails', [])
                            for email in sent_emails:
                                if email.get('sent'):
                                    print(f"  OK Email sent to: {email.get('email')}")
                                else:
                                    print(f"  ERROR Email failed to: {email.get('email')}: {email.get('error')}")
                        else:
                            print(f"Function called: {call.get('name')}")
                else:
                    print("No function calls made - AI may not have understood the email request")
                    
            else:
                print(f"ERROR: AI query failed: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to send AI email: {str(e)}")
    
    # Test 3: Create coupon and send email combined
    print("\n3. Testing combined coupon creation and email sending...")
    
    combined_message = {
        "message": "Create a 25% discount coupon for hf159hf@gmail.com and send them an email about it",
        "conversation_id": None
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/business-ai/text-query",
                headers=ai_headers,
                json=combined_message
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
                        success_count = result.get('successfully_created', 0)
                        failed_count = result.get('failed_count', 0)
                        print(f"  Coupons created: {success_count}")
                        print(f"  Coupons failed: {failed_count}")
                        
                        for coupon in result.get('created_coupons', []):
                            if coupon.get('created'):
                                print(f"    OK Coupon: {coupon.get('coupon_code')}")
                            else:
                                print(f"    ERROR Coupon failed: {coupon.get('error')}")
                    
                    elif call.get('name') == 'send_coupon_emails':
                        result = call.get('result', {})
                        success_count = result.get('successfully_sent', 0)
                        failed_count = result.get('failed_count', 0)
                        print(f"  Emails sent: {success_count}")
                        print(f"  Emails failed: {failed_count}")
                        
                        for email in result.get('sent_emails', []):
                            if email.get('sent'):
                                print(f"    OK Email sent to: {email.get('email')}")
                            else:
                                print(f"    ERROR Email failed to: {email.get('email')}: {email.get('error')}")
                    
            else:
                print(f"ERROR: Combined query failed: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to process combined query: {str(e)}")
    
    print("\n" + "=" * 50)
    print("Email Sending Test Completed")
    print("=" * 50)
    
    return True

if __name__ == "__main__":
    asyncio.run(test_email_sending())