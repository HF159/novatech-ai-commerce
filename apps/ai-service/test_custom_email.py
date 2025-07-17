#!/usr/bin/env python3
"""
Test script to verify custom email functionality
"""

import asyncio
import httpx
import json
from datetime import datetime

BASE_URL = "http://localhost:8002"
LARAVEL_URL = "http://localhost:8000"
ADMIN_TOKEN = "28|LbllJ4DGPasZnwq9MfhI6zAaTllkJBx15eGxrbfQdd51d5fc"

async def test_custom_email_functionality():
    """Test custom email functionality"""
    
    print("TESTING: Custom Email Functionality")
    print("=" * 50)
    
    # Test 1: Direct Laravel API call
    print("\n1. Testing direct Laravel custom email API...")
    
    headers = {
        "Authorization": f"Bearer {ADMIN_TOKEN}",
        "Content-Type": "application/json"
    }
    
    email_data = {
        "to_email": "customer@example.com",
        "to_name": "John Doe",
        "subject": "Custom Email Test",
        "message": "Hello John,\n\nThis is a custom email sent through our system.\n\nBest regards,\nThe Team",
        "from_name": "Customer Support"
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
                print(f"SUCCESS: Custom email sent successfully")
                print(f"Response: {json.dumps(data, indent=2)}")
            else:
                print(f"ERROR: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to send custom email: {str(e)}")
    
    # Test 2: AI Assistant custom email sending
    print("\n2. Testing AI assistant custom email sending...")
    
    ai_headers = {
        "Authorization": f"Bearer {ADMIN_TOKEN}",
        "Content-Type": "application/json"
    }
    
    ai_message = {
        "message": "Send a custom email to test@example.com from Customer Support with subject 'Welcome to Our Store' and message 'Hello! Welcome to our store. We are excited to have you as a customer!'",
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
                        if call.get('name') == 'send_custom_email':
                            result = call.get('result', {})
                            print(f"\nCustom email sending result:")
                            print(f"  Success: {result.get('success')}")
                            print(f"  Message: {result.get('message')}")
                            
                            if result.get('success'):
                                data_info = result.get('data', {})
                                print(f"  To: {data_info.get('to_email')}")
                                print(f"  Subject: {data_info.get('subject')}")
                                print(f"  From: {data_info.get('from_name', 'Default')}")
                                print(f"  Sent at: {data_info.get('sent_at', 'N/A')}")
                            else:
                                print(f"  Error: {result.get('error')}")
                        else:
                            print(f"Function called: {call.get('name')}")
                else:
                    print("No function calls made - AI may not have understood the email request")
                    
            else:
                print(f"ERROR: AI query failed: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to send AI custom email: {str(e)}")
    
    # Test 3: AI Assistant with all parameters
    print("\n3. Testing AI assistant with all custom email parameters...")
    
    detailed_message = {
        "message": "Send a custom email to valued.customer@example.com with recipient name 'Sarah Johnson', subject 'Your Order Status Update', message 'Dear Sarah,\n\nYour order #12345 has been processed and will ship tomorrow.\n\nThank you for your business!', and sender name 'Order Processing Team'",
        "conversation_id": None
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/business-ai/text-query",
                headers=ai_headers,
                json=detailed_message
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
                    
                    if call.get('name') == 'send_custom_email':
                        result = call.get('result', {})
                        print(f"  Success: {result.get('success')}")
                        print(f"  Message: {result.get('message')}")
                        
                        if result.get('success'):
                            data_info = result.get('data', {})
                            print(f"  Details:")
                            print(f"    To: {data_info.get('to_email')}")
                            print(f"    Recipient: {data_info.get('to_name')}")
                            print(f"    Subject: {data_info.get('subject')}")
                            print(f"    From: {data_info.get('from_name')}")
                            print(f"    Sent at: {data_info.get('sent_at')}")
                        else:
                            print(f"  Error: {result.get('error')}")
                            print(f"  Details: {result.get('details')}")
                    
            else:
                print(f"ERROR: Detailed query failed: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Failed to process detailed query: {str(e)}")
    
    print("\n" + "=" * 50)
    print("Custom Email Test Completed")
    print("=" * 50)
    
    return True

if __name__ == "__main__":
    asyncio.run(test_custom_email_functionality())