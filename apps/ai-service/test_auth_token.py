#!/usr/bin/env python3
"""
Test script to verify admin token authentication
"""

import asyncio
import httpx
import json
from datetime import datetime

LARAVEL_URL = "http://localhost:8000"
ADMIN_TOKEN = "28|LbllJ4DGPasZnwq9MfhI6zAaTllkJBx15eGxrbfQdd51d5fc"

async def test_admin_token():
    """Test admin token validity"""
    
    print("TESTING: Admin Token Authentication")
    print("=" * 50)
    
    headers = {
        "Authorization": f"Bearer {ADMIN_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Test endpoints that require admin authentication
    test_endpoints = [
        {"method": "GET", "path": "/api/auth/user", "description": "Get current user"},
        {"method": "GET", "path": "/api/admin/users", "description": "Get admin users"},
        {"method": "GET", "path": "/api/admin/orders", "description": "Get admin orders"},
        {"method": "GET", "path": "/api/admin/coupons", "description": "Get admin coupons"},
    ]
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for i, endpoint in enumerate(test_endpoints, 1):
            print(f"\n{i}. Testing {endpoint['description']}...")
            print(f"   {endpoint['method']} {endpoint['path']}")
            
            try:
                response = await client.request(
                    method=endpoint["method"],
                    url=f"{LARAVEL_URL}{endpoint['path']}",
                    headers=headers
                )
                
                print(f"   Status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"   SUCCESS: Authentication valid")
                    if isinstance(data, dict):
                        if "data" in data:
                            print(f"   Data type: {type(data['data'])}")
                            if isinstance(data['data'], list):
                                print(f"   Records: {len(data['data'])}")
                        elif "name" in data:
                            print(f"   User: {data.get('name')} ({data.get('email')})")
                            print(f"   Role: {data.get('role')}")
                elif response.status_code == 401:
                    error_data = response.json()
                    print(f"   ERROR: Authentication failed")
                    print(f"   Message: {error_data.get('message')}")
                    print(f"   Error: {error_data.get('error')}")
                else:
                    print(f"   ERROR: {response.status_code}")
                    print(f"   Response: {response.text[:200]}...")
                    
            except Exception as e:
                print(f"   ERROR: Request failed: {str(e)}")
    
    print("\n" + "=" * 50)
    
    # Test coupon creation specifically
    print("\nTesting coupon creation...")
    
    coupon_data = {
        "code": "TEST123",
        "discount_type": "percentage",
        "discount_value": 10,
        "minimum_order_amount": 0,
        "usage_limit": 1,
        "expires_at": "2025-07-17T23:59:59",
        "is_active": True,
        "created_by": "test_system"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{LARAVEL_URL}/api/admin/coupons/quick-create",
                headers=headers,
                json=coupon_data
            )
            
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text}")
            
        except Exception as e:
            print(f"ERROR: {str(e)}")
    
    print("\n" + "=" * 50)
    print("Authentication Test Completed")
    print("=" * 50)

if __name__ == "__main__":
    asyncio.run(test_admin_token())