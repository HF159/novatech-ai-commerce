#!/usr/bin/env python3
"""
Laravel API Verification Tool

Tests which Laravel endpoints are actually available and working.
"""

import asyncio
import httpx
import json
from typing import Dict, List

class LaravelAPITester:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.results = {}
        
    async def test_endpoint(self, method: str, endpoint: str, description: str, auth_required: bool = False):
        """Test a single Laravel endpoint"""
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                headers = {}
                if auth_required:
                    # Add test auth header if needed
                    headers["Authorization"] = "Bearer test-token"
                
                if method.upper() == "GET":
                    response = await client.get(f"{self.base_url}{endpoint}", headers=headers)
                elif method.upper() == "POST":
                    response = await client.post(f"{self.base_url}{endpoint}", headers=headers, json={})
                
                status = response.status_code
                
                if status == 200:
                    result = "OK AVAILABLE"
                elif status == 401:
                    result = "AUTH REQUIRES AUTH"
                elif status == 404:
                    result = "ERROR NOT FOUND"
                elif status == 405:
                    result = "ERROR METHOD NOT ALLOWED"
                else:
                    result = f"WARNING STATUS {status}"
                
                self.results[endpoint] = {
                    "status": status,
                    "result": result,
                    "description": description
                }
                
                print(f"{result:20} {endpoint:35} - {description}")
                
        except Exception as e:
            self.results[endpoint] = {
                "status": "ERROR",
                "result": f"ERROR: {str(e)}",
                "description": description
            }
            print(f"ERROR{'':<13} {endpoint:35} - {str(e)}")
    
    async def test_all_endpoints(self):
        """Test all Laravel endpoints that FastAPI expects"""
        
        print("TESTING LARAVEL API ENDPOINTS")
        print("=" * 80)
        
        # Basic endpoints
        print("\nBASIC ENDPOINTS:")
        await self.test_endpoint("GET", "/api/products", "Product listing")
        await self.test_endpoint("GET", "/api/categories", "Categories")
        await self.test_endpoint("GET", "/api/health", "Health check")
        
        # Admin endpoints that FastAPI uses
        print("\nADMIN ENDPOINTS (FastAPI Dependencies):")
        await self.test_endpoint("GET", "/api/admin/orders/summary", "Orders summary for dashboard", True)
        await self.test_endpoint("GET", "/api/admin/orders/recent", "Recent orders list", True)
        await self.test_endpoint("GET", "/api/admin/orders/stats", "Order statistics", True)
        await self.test_endpoint("GET", "/api/admin/customers/analytics", "Customer analytics", True)
        await self.test_endpoint("GET", "/api/admin/users/stats", "User statistics", True)
        await self.test_endpoint("GET", "/api/admin/products/stats", "Product statistics", True)
        
        # Customer management
        print("\nCUSTOMER MANAGEMENT:")
        await self.test_endpoint("GET", "/api/admin/customers/123", "Get customer details", True)
        await self.test_endpoint("POST", "/api/admin/emails/send", "Send customer email", True)
        
        # Authentication endpoints
        print("\nAUTHENTICATION:")
        await self.test_endpoint("POST", "/api/auth/login", "User login")
        await self.test_endpoint("GET", "/api/auth/user", "Get authenticated user", True)
        await self.test_endpoint("POST", "/api/auth/logout", "User logout", True)
        
        # Standard ecommerce endpoints
        print("\nECOMMERCE ENDPOINTS:")
        await self.test_endpoint("GET", "/api/cart", "Get cart", True)
        await self.test_endpoint("POST", "/api/cart", "Add to cart", True)
        await self.test_endpoint("GET", "/api/orders", "Get user orders", True)
        await self.test_endpoint("POST", "/api/orders", "Create order", True)
        
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)
        
        available = sum(1 for r in self.results.values() if r["status"] == 200)
        auth_required = sum(1 for r in self.results.values() if r["status"] == 401)
        not_found = sum(1 for r in self.results.values() if r["status"] == 404)
        total = len(self.results)
        
        print(f"Available: {available}")
        print(f"Requires Auth: {auth_required}")
        print(f"Not Found: {not_found}")
        print(f"Total Tested: {total}")
        
        print("\nMISSING ENDPOINTS NEEDED BY FASTAPI:")
        for endpoint, result in self.results.items():
            if result["status"] == 404 and "admin" in endpoint:
                print(f"   ERROR {endpoint} - {result['description']}")
        
        return self.results

async def main():
    """Run Laravel API tests"""
    print("Laravel API Verification Tool")
    print("Testing which endpoints are available for FastAPI integration")
    print()
    
    tester = LaravelAPITester()
    results = await tester.test_all_endpoints()
    
    # Save results to file
    with open("laravel_api_test_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\nResults saved to: laravel_api_test_results.json")

if __name__ == "__main__":
    asyncio.run(main())