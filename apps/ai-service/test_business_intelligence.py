#!/usr/bin/env python3
"""
Business Intelligence Integration Test Script

Run this script to test that the BI service properly integrates with Laravel endpoints.
"""

import asyncio
import json
import sys
import os
from datetime import datetime, timedelta

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.services.business_intelligence import business_intelligence_service
from app.services.laravel_integration import laravel_client
from app.models.business import BusinessQuery, AnalyticsQueryType, TimeFrame

async def test_laravel_connection():
    """Test basic Laravel API connectivity"""
    print("🔗 Testing Laravel API Connection...")
    try:
        connection_status = await laravel_client.verify_connection()
        if connection_status:
            print("✅ Laravel API connection successful")
            return True
        else:
            print("❌ Laravel API connection failed")
            return False
    except Exception as e:
        print(f"❌ Laravel API connection error: {str(e)}")
        return False

async def test_sales_analytics():
    """Test sales analytics integration"""
    print("\n📊 Testing Sales Analytics...")
    try:
        # Create a sales trends query
        query = BusinessQuery(
            query_id="test_sales",
            query_type=AnalyticsQueryType.SALES_TRENDS,
            time_frame=TimeFrame.MONTHLY,
            start_date=datetime.now() - timedelta(days=30),
            end_date=datetime.now()
        )
        
        result = await business_intelligence_service._analyze_sales_trends(query)
        
        if "error" in result:
            print(f"❌ Sales analytics failed: {result['error']}")
            return False
        
        print("✅ Sales analytics successful")
        print(f"   Revenue: ${result.get('period_summary', {}).get('total_revenue', 0):,.2f}")
        print(f"   Orders: {result.get('period_summary', {}).get('total_orders', 0)}")
        print(f"   Growth Rate: {result.get('period_summary', {}).get('growth_rate', 0):+.1f}%")
        return True
        
    except Exception as e:
        print(f"❌ Sales analytics error: {str(e)}")
        return False

async def test_inventory_analytics():
    """Test inventory analytics integration"""
    print("\n📦 Testing Inventory Analytics...")
    try:
        query = BusinessQuery(
            query_id="test_inventory",
            query_type=AnalyticsQueryType.INVENTORY_ANALYSIS
        )
        
        result = await business_intelligence_service._analyze_inventory(query)
        
        if "error" in result:
            print(f"❌ Inventory analytics failed: {result['error']}")
            return False
        
        print("✅ Inventory analytics successful")
        print(f"   Total Products: {result.get('inventory_summary', {}).get('total_products', 0)}")
        print(f"   In Stock: {result.get('stock_levels', {}).get('in_stock', 0)}")
        print(f"   Low Stock: {result.get('stock_levels', {}).get('low_stock', 0)}")
        print(f"   Out of Stock: {result.get('stock_levels', {}).get('out_of_stock', 0)}")
        return True
        
    except Exception as e:
        print(f"❌ Inventory analytics error: {str(e)}")
        return False

async def test_customer_analytics():
    """Test customer analytics integration"""
    print("\n👥 Testing Customer Analytics...")
    try:
        query = BusinessQuery(
            query_id="test_customers",
            query_type=AnalyticsQueryType.CUSTOMER_INSIGHTS
        )
        
        result = await business_intelligence_service._analyze_customers(query)
        
        if "error" in result:
            print(f"❌ Customer analytics failed: {result['error']}")
            return False
        
        print("✅ Customer analytics successful")
        print(f"   Total Customers: {result.get('customer_overview', {}).get('total_customers', 0)}")
        print(f"   New Customers: {result.get('customer_overview', {}).get('new_customers', 0)}")
        print(f"   Retention Rate: {result.get('customer_overview', {}).get('retention_rate', 0):.1f}%")
        return True
        
    except Exception as e:
        print(f"❌ Customer analytics error: {str(e)}")
        return False

async def test_full_business_query():
    """Test complete business intelligence query processing"""
    print("\n🧠 Testing Full Business Intelligence Query...")
    try:
        query = BusinessQuery(
            query_id="test_full_bi",
            query_type=AnalyticsQueryType.PERFORMANCE_METRICS,
            time_frame=TimeFrame.MONTHLY
        )
        
        result = await business_intelligence_service.process_business_query(query, "test_user")
        
        if not result:
            print("❌ Full BI query failed - no result")
            return False
        
        print("✅ Full BI query successful")
        print(f"   Processing Time: {result.processing_time:.2f}s")
        print(f"   Confidence Score: {result.confidence_score:.2f}")
        print(f"   Key Findings: {len(result.key_findings)}")
        print(f"   Recommendations: {len(result.recommendations)}")
        return True
        
    except Exception as e:
        print(f"❌ Full BI query error: {str(e)}")
        return False

async def test_laravel_endpoints_directly():
    """Test Laravel endpoints directly"""
    print("\n🎯 Testing Laravel Endpoints Directly...")
    
    endpoints_to_test = [
        ("/api/admin/orders/stats", "Sales Stats"),
        ("/api/admin/products/stats", "Product Stats"), 
        ("/api/admin/users/stats", "User Stats")
    ]
    
    results = {}
    
    for endpoint, name in endpoints_to_test:
        try:
            if "orders" in endpoint:
                data = await laravel_client.get_sales_analytics()
            elif "products" in endpoint:
                data = await laravel_client.get_inventory_analytics()
            elif "users" in endpoint:
                data = await laravel_client.get_customer_analytics()
            
            if data and not data.get("error"):
                print(f"✅ {name} endpoint working")
                results[name] = True
            else:
                print(f"❌ {name} endpoint failed: {data.get('error', 'No data')}")
                results[name] = False
                
        except Exception as e:
            print(f"❌ {name} endpoint error: {str(e)}")
            results[name] = False
    
    return all(results.values())

def print_test_summary(results):
    """Print test summary"""
    print("\n" + "="*50)
    print("📋 TEST SUMMARY")
    print("="*50)
    
    total_tests = len(results)
    passed_tests = sum(results.values())
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:<30} {status}")
    
    print("-"*50)
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print(f"Success Rate: {passed_tests/total_tests*100:.1f}%")
    
    if passed_tests == total_tests:
        print("\n🎉 ALL TESTS PASSED! Business Intelligence integration is working correctly.")
    else:
        print(f"\n⚠️  {total_tests - passed_tests} test(s) failed. Please check Laravel API connectivity and endpoints.")

async def main():
    """Run all tests"""
    print("🚀 Starting Business Intelligence Integration Tests")
    print("="*60)
    
    test_results = {}
    
    # Test 1: Laravel Connection
    test_results["Laravel Connection"] = await test_laravel_connection()
    
    # Test 2: Laravel Endpoints
    test_results["Laravel Endpoints"] = await test_laravel_endpoints_directly()
    
    # Test 3: Sales Analytics
    test_results["Sales Analytics"] = await test_sales_analytics()
    
    # Test 4: Inventory Analytics  
    test_results["Inventory Analytics"] = await test_inventory_analytics()
    
    # Test 5: Customer Analytics
    test_results["Customer Analytics"] = await test_customer_analytics()
    
    # Test 6: Full BI Query
    test_results["Full BI Query"] = await test_full_business_query()
    
    # Print summary
    print_test_summary(test_results)

if __name__ == "__main__":
    asyncio.run(main())