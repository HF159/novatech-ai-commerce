#!/usr/bin/env python3
"""
Detailed health check for the AI ecommerce system.
"""

import sys
import os
import asyncio
import json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

async def check_detailed_health():
    """Check detailed system health"""
    try:
        import httpx
        
        async with httpx.AsyncClient(timeout=15) as client:
            print("Testing detailed health...")
            
            # Test main health endpoint
            try:
                health_response = await client.get("http://localhost:3001/health")
                if health_response.status_code == 200:
                    health_data = health_response.json()
                    print(f"System Status: {health_data.get('status', 'unknown')}")
                    print(f"Database Status: {health_data.get('database_status', 'unknown')}")
                    print(f"AI Service Status: {health_data.get('ai_service_status', 'unknown')}")
                    print(f"Laravel Integration: {health_data.get('laravel_integration_status', 'unknown')}")
                    return True
                else:
                    print(f"Health check failed: {health_response.status_code}")
                    return False
            except Exception as e:
                print(f"Health check error: {str(e)}")
                return False
                
    except ImportError as e:
        print(f"Missing dependencies: {e}")
        return False

if __name__ == "__main__":
    print("Detailed Health Check")
    print("=" * 30)
    result = asyncio.run(check_detailed_health())
    
    if result:
        print("\nHealth check completed successfully")
    else:
        print("\nHealth check failed")