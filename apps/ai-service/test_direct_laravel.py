#!/usr/bin/env python3
"""
Test script to call Laravel directly to verify it's working
"""

import asyncio
import httpx
import json

async def test_laravel_direct():
    """Test Laravel coupon creation directly"""
    
    # Use the same token you used in Postman
    headers = {
        "Authorization": "Bearer 28|LbllJ4DGPasZnwq9MfhI6zAaTllkJBx15eGxrbfQdd51d5fc",
        "Content-Type": "application/json"
    }
    
    data = {
        "discount_amount": "20",
        "discount_type": "percentage",
        "expires_in_hours": "24",
        "description": "the coupon"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        
        print("TESTING: Direct Laravel API call")
        print("=" * 40)
        
        # Test direct call to Laravel
        response = await client.post(
            "http://localhost:8000/api/admin/coupons/quick-create",
            headers=headers,
            json=data
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS: Coupon created")
            print(f"Response: {json.dumps(data, indent=2)}")
        else:
            print(f"ERROR: {response.status_code}")
            print(f"Response: {response.text}")
        
        return response.status_code == 200

if __name__ == "__main__":
    asyncio.run(test_laravel_direct())