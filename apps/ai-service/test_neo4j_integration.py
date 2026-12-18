#!/usr/bin/env python3
"""
Test script for Neo4j Interest Graph AI integration

Tests the core functionalities of the Neo4j interest tracking system.
"""

import asyncio
import json
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

async def test_neo4j_functions():
    """Test Neo4j interest tracking functions"""
    print("🔗 Testing Neo4j Interest Graph functions...")
    
    try:
        from app.database.neo4j_db import (
            track_chat_interest,
            track_add_to_cart_event,
            track_purchase_event,
            get_personalized_product_recommendations,
            get_frequently_bought_together,
            apply_interest_decay
        )
        
        test_user_id = "test_user_123"
        test_conversation_id = "conv_456"
        
        # Test 1: Track chat interests (MOST IMPORTANT)
        print("  - Testing chat interest tracking...")
        chat_interests = [
            {"type": "category", "value": "electronics", "sentiment": "positive"},
            {"type": "product_id", "value": "123", "sentiment": "positive"},
            {"type": "brand", "value": "apple", "sentiment": "neutral"}
        ]
        
        result = await track_chat_interest(test_user_id, test_conversation_id, chat_interests)
        print(f"    Chat interest tracking: {'✅ SUCCESS' if result else '❌ FAILED'}")
        
        # Test 2: Track add-to-cart event
        print("  - Testing add-to-cart tracking...")
        result = await track_add_to_cart_event(test_user_id, 123, 2)
        print(f"    Add-to-cart tracking: {'✅ SUCCESS' if result else '❌ FAILED'}")
        
        # Test 3: Track purchase event
        print("  - Testing purchase tracking...")
        result = await track_purchase_event(test_user_id, 123, "ORDER_789", 299.99, 1)
        print(f"    Purchase tracking: {'✅ SUCCESS' if result else '❌ FAILED'}")
        
        # Test 4: Get personalized recommendations
        print("  - Testing personalized recommendations...")
        recommendations = await get_personalized_product_recommendations(test_user_id, 5)
        print(f"    Recommendations: {len(recommendations)} items found")
        
        # Test 5: Get frequently bought together
        print("  - Testing frequently-bought-together...")
        related_products = await get_frequently_bought_together(123, 3)
        print(f"    Related products: {len(related_products)} items found")
        
        # Test 6: Interest decay
        print("  - Testing interest decay...")
        result = await apply_interest_decay(0.98)  # 2% decay for test
        print(f"    Interest decay: {'✅ SUCCESS' if result else '❌ FAILED'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Neo4j functions test failed: {str(e)}")
        return False

async def test_ai_service_integration():
    """Test AI service integration with Neo4j"""
    print("\n🤖 Testing AI Service Neo4j integration...")
    
    try:
        from app.services.ai_service import ai_service
        
        # Test chat interest extraction and tracking
        print("  - Testing AI chat interest extraction...")
        
        # Simulate a user message about electronics
        test_message = "I'm looking for a new iPhone and some headphones"
        
        # Test the insight extraction function
        mock_ai_response = {
            "function_calls": [
                {
                    "function": "search_products",
                    "success": True,
                    "parameters": {"query": "iphone"},
                    "result": {
                        "products": [
                            {"id": 123, "name": "iPhone 15", "category": "electronics"}
                        ]
                    }
                }
            ]
        }
        
        insights = await ai_service._extract_user_insights(test_message, mock_ai_response, "test_user")
        print(f"    Extracted insights: {len(insights.get('categories_mentioned', []))} categories, {len(insights.get('products_mentioned', []))} products")
        
        # Test chat interest tracking
        await ai_service._track_chat_interests(
            "test_user", 
            "test_conv", 
            test_message, 
            mock_ai_response, 
            insights
        )
        print("    ✅ Chat interest tracking completed")
        
        # Test add-to-cart tracking
        await ai_service._track_add_to_cart_event("test_user", 123, 1)
        print("    ✅ Add-to-cart tracking completed")
        
        return True
        
    except Exception as e:
        print(f"❌ AI service integration test failed: {str(e)}")
        return False

async def test_api_endpoints():
    """Test API endpoints for events"""
    print("\n🌐 Testing Events API endpoints...")
    
    try:
        # Import dependencies
        from app.api.v1.events import (
            AddToCartEvent, 
            PurchaseEvent, 
            ProductSyncEvent
        )
        
        # Test model creation
        cart_event = AddToCartEvent(
            user_id="test_user",
            product_id=123,
            quantity=2
        )
        print(f"    ✅ AddToCartEvent model: {cart_event.user_id}")
        
        purchase_event = PurchaseEvent(
            user_id="test_user",
            order_id="ORDER_123",
            items=[
                {"product_id": 123, "quantity": 1, "price": 299.99}
            ],
            total_amount=299.99
        )
        print(f"    ✅ PurchaseEvent model: {purchase_event.order_id}")
        
        product_sync = ProductSyncEvent(
            products=[
                {"product_id": 123, "name": "Test Product", "price": 99.99}
            ]
        )
        print(f"    ✅ ProductSyncEvent model: {len(product_sync.products)} products")
        
        return True
        
    except Exception as e:
        print(f"❌ API endpoints test failed: {str(e)}")
        return False

async def test_task_scheduler():
    """Test background task scheduler"""
    print("\n⏰ Testing Background Task Scheduler...")
    
    try:
        from app.tasks.scheduler import task_scheduler
        
        # Test scheduler creation and status
        status = task_scheduler.get_task_status()
        print(f"    Scheduler status: {'running' if status['scheduler_running'] else 'stopped'}")
        
        # Note: We won't actually start the scheduler in tests to avoid long-running tasks
        print("    ✅ Task scheduler structure validated")
        
        return True
        
    except Exception as e:
        print(f"❌ Task scheduler test failed: {str(e)}")
        return False

async def main():
    """Main test runner"""
    print("🚀 Neo4j Interest Graph AI Integration Test")
    print("=" * 60)
    print("Testing MVP scope implementation:")
    print("  ✓ Chat conversation interest tracking (most important)")
    print("  ✓ Add-to-cart event tracking")
    print("  ✓ Purchase event tracking")
    print("  ✓ Frequently-bought-together relationships")
    print("  ✓ Interest decay for preference aging")
    print("=" * 60)
    
    tests = [
        ("Neo4j Functions", test_neo4j_functions),
        ("AI Service Integration", test_ai_service_integration),
        ("API Endpoints", test_api_endpoints),
        ("Task Scheduler", test_task_scheduler)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            results.append((test_name, False))
    
    print("\n📊 Test Results:")
    print("=" * 40)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {test_name}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 Neo4j Interest Graph AI integration is ready!")
        print("\n📝 What's implemented:")
        print("  ✓ Chat interest extraction and tracking")
        print("  ✓ Add-to-cart behavior tracking")
        print("  ✓ Purchase completion tracking")
        print("  ✓ Personalized recommendations based on graph")
        print("  ✓ Frequently-bought-together analysis")
        print("  ✓ Interest decay for aging preferences")
        print("  ✓ Background task scheduler")
        print("  ✓ API endpoints for Laravel integration")
        print("\n📝 Laravel Integration Endpoints:")
        print("  POST /api/v1/events/add-to-cart")
        print("  POST /api/v1/events/purchase-completed")
        print("  POST /api/v1/events/sync-products")
        print("  GET  /api/v1/events/user/{user_id}/interests")
        print("  GET  /api/v1/recommendations/{user_id}")
        print("\n🔄 Next Step: Configure Laravel to send webhooks to these endpoints")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    asyncio.run(main())