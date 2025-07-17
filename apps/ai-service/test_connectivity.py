#!/usr/bin/env python3
"""
Simple connectivity test for the AI ecommerce production system.
Tests basic endpoints without complex functionality.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

def test_basic_connectivity():
    """Test basic server connectivity"""
    try:
        import httpx
        import asyncio
        
        async def check_servers():
            print("Testing FastAPI AI Service...")
            try:
                async with httpx.AsyncClient(timeout=10) as client:
                    # Test FastAPI health endpoint
                    fastapi_response = await client.get("http://localhost:3001/health")
                    if fastapi_response.status_code == 200:
                        print("OK: FastAPI AI Service is running")
                        health_data = fastapi_response.json()
                        print(f"  Status: {health_data.get('status', 'unknown')}")
                        return True
                    else:
                        print(f"ERROR: FastAPI AI Service error: {fastapi_response.status_code}")
                        return False
            except Exception as e:
                print(f"ERROR: FastAPI AI Service connection failed: {str(e)}")
                return False
        
        # Run the async test
        return asyncio.run(check_servers())
        
    except ImportError as e:
        print(f"Missing dependencies: {e}")
        print("Please install: pip install httpx")
        return False
    except Exception as e:
        print(f"Test failed: {e}")
        return False

if __name__ == "__main__":
    print("Simple Connectivity Test")
    print("=" * 30)
    print("Prerequisites:")
    print("1. FastAPI AI service should be running on localhost:3001")
    print("2. (Optional) Laravel backend on localhost:8000")
    print()
    
    if test_basic_connectivity():
        print("\nBasic connectivity test PASSED")
        print("You can now run the full production test.")
    else:
        print("\nBasic connectivity test FAILED")
        print("Please start the FastAPI server first:")
        print("  python app/main.py")