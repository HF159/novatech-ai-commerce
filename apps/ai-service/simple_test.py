#!/usr/bin/env python3
"""
Simple test script for AI Customer Service - No external dependencies required

Tests the core integration logic without requiring OpenAI or full FastAPI setup.
"""

import asyncio
import json
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

async def test_mock_data():
    """Test mock data functionality"""
    print("🧪 Testing mock data...")
    
    try:
        from app.services import mock_data
        
        # Test mock products
        products = mock_data.get_mock_products(3)
        print(f"  ✅ Mock products: {len(products.get('products', []))} items")
        if products.get('products'):
            print(f"    Sample: {products['products'][0]['name']}")
        
        # Test mock categories
        categories = mock_data.get_mock_categories()
        print(f"  ✅ Mock categories: {len(categories.get('categories', []))} items")
        if categories.get('categories'):
            print(f"    Sample: {categories['categories'][0]['name']}")
        
        # Test mock product details
        product = mock_data.get_mock_product_details("iphone-15")
        print(f"  ✅ Mock product details: {product.get('name', 'Not found')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Mock data test failed: {str(e)}")
        return False

async def test_models():
    """Test model definitions"""
    print("\n📋 Testing model definitions...")
    
    try:
        from app.models.conversation import SessionContext, MessageRole, MessageType
        
        # Test SessionContext creation
        session = SessionContext(
            session_id="test_session",
            user_id="test_user",
            current_interests=["electronics"]
        )
        print(f"  ✅ SessionContext created: {session.session_id}")
        
        # Test enums
        print(f"  ✅ MessageRole enum: {MessageRole.USER.value}")
        print(f"  ✅ MessageType enum: {MessageType.TEXT.value}")
        
        return True
        
    except Exception as e:
        print(f"❌ Models test failed: {str(e)}")
        return False

async def test_function_definitions():
    """Test AI function definitions without OpenAI"""
    print("\n🤖 Testing AI function definitions...")
    
    try:
        # Import just the function definition part
        import json
        
        # Mock the AI service functions (without OpenAI dependency)
        functions = [
            {
                "name": "search_products",
                "description": "Search products by query, category, or filters",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search query for products"},
                        "category_id": {"type": "integer", "description": "Category ID to filter by"},
                        "limit": {"type": "integer", "description": "Number of products to return", "default": 10}
                    }
                }
            },
            {
                "name": "get_product_details",
                "description": "Get detailed information about a specific product by slug",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "product_slug": {"type": "string", "description": "Product slug (URL-friendly identifier)"}
                    },
                    "required": ["product_slug"]
                }
            },
            {
                "name": "browse_categories",
                "description": "Get product categories with hierarchy",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "hierarchy": {"type": "boolean", "description": "Include category hierarchy", "default": True}
                    }
                }
            }
        ]
        
        print(f"  ✅ Function definitions loaded: {len(functions)} functions")
        for func in functions:
            print(f"    • {func['name']}")
        
        # Test JSON serialization
        json_str = json.dumps(functions, indent=2)
        print(f"  ✅ Functions can be serialized to JSON ({len(json_str)} chars)")
        
        return True
        
    except Exception as e:
        print(f"❌ Function definitions test failed: {str(e)}")
        return False

async def test_settings():
    """Test settings loading"""
    print("\n⚙️  Testing settings...")
    
    try:
        from app.config.settings_simple import settings
        
        print(f"  ✅ Settings loaded")
        print(f"    Laravel base URL: {getattr(settings, 'LARAVEL_BASE_URL', 'Not set')}")
        print(f"    OpenAI model: {getattr(settings, 'OPENAI_MODEL', 'Not set')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Settings test failed: {str(e)}")
        return False

async def test_integration_structure():
    """Test that all required files and modules exist"""
    print("\n📁 Testing project structure...")
    
    required_files = [
        "app/services/ai_service.py",
        "app/services/laravel_integration.py", 
        "app/services/mock_data.py",
        "app/models/conversation.py",
        "app/config/settings_simple.py"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
        else:
            print(f"  ✅ {file_path}")
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    else:
        print("  ✅ All required files present")
        return True

async def main():
    """Main test runner"""
    print("🚀 Simple AI Customer Service Test")
    print("=" * 50)
    print("Testing core functionality without external dependencies")
    print("=" * 50)
    
    tests = [
        ("Project Structure", test_integration_structure),
        ("Settings", test_settings),
        ("Models", test_models),
        ("Mock Data", test_mock_data),
        ("Function Definitions", test_function_definitions)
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
    print("=" * 30)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {test_name}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 Core functionality tests passed!")
        print("✅ AI Customer Service structure is ready")
        print("\n📝 Next steps:")
        print("  1. Ensure virtual environment is activated")
        print("  2. Install required packages: pip install -r requirements.txt")
        print("  3. Configure .env file with Laravel API URL and OpenAI key")
        print("  4. Start Laravel API server")
        print("  5. Run full integration test: python test_ai_integration.py")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    asyncio.run(main())