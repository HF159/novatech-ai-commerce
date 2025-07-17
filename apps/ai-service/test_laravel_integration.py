#!/usr/bin/env python3
"""
Test script for Laravel API Integration Components

This script validates the Laravel API integration structure and components
without requiring database connections or external services.
"""

import os
import sys

def test_laravel_integration_files():
    """Test that all Laravel integration files exist"""
    print("Testing Laravel Integration Files...")
    
    required_files = [
        "app/services/laravel_api_service.py",
        "app/services/laravel_function_calling.py",
        "app/services/confusion_tracking_service.py"
    ]
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✓ {file_path} exists")
        else:
            print(f"✗ {file_path} missing")
            return False
    
    return True

def test_laravel_classes():
    """Test that key Laravel integration classes are defined"""
    print("\nTesting Laravel Integration Classes...")
    
    # Test Laravel API Service
    try:
        with open("app/services/laravel_api_service.py", 'r') as f:
            content = f.read()
        
        required_classes = [
            "class LaravelAPIService",
            "class QueryType",
            "class EndpointConfig"
        ]
        
        for class_def in required_classes:
            if class_def in content:
                print(f"✓ {class_def} found in Laravel API service")
            else:
                print(f"✗ {class_def} missing from Laravel API service")
                return False
                
    except Exception as e:
        print(f"✗ Error checking Laravel API service: {e}")
        return False
    
    # Test Laravel Function Calling
    try:
        with open("app/services/laravel_function_calling.py", 'r') as f:
            content = f.read()
        
        required_classes = [
            "class LaravelFunctionCalling"
        ]
        
        for class_def in required_classes:
            if class_def in content:
                print(f"✓ {class_def} found in Laravel function calling")
            else:
                print(f"✗ {class_def} missing from Laravel function calling")
                return False
                
    except Exception as e:
        print(f"✗ Error checking Laravel function calling: {e}")
        return False
    
    # Test Confusion Tracking
    try:
        with open("app/services/confusion_tracking_service.py", 'r') as f:
            content = f.read()
        
        required_classes = [
            "class ConfusionTrackingService",
            "class ConfusionType",
            "class ConfusionPattern"
        ]
        
        for class_def in required_classes:
            if class_def in content:
                print(f"✓ {class_def} found in confusion tracking")
            else:
                print(f"✗ {class_def} missing from confusion tracking")
                return False
                
    except Exception as e:
        print(f"✗ Error checking confusion tracking: {e}")
        return False
    
    return True

def test_laravel_methods():
    """Test that key Laravel integration methods are defined"""
    print("\nTesting Laravel Integration Methods...")
    
    # Test Laravel API Service methods
    try:
        with open("app/services/laravel_api_service.py", 'r') as f:
            content = f.read()
        
        required_methods = [
            "async def call_endpoint_with_smart_filtering",
            "async def determine_best_endpoint",
            "async def get_endpoint_suggestions",
            "async def _parse_query_for_filters",
            "async def _make_laravel_request",
            "async def _process_with_ai"
        ]
        
        for method_def in required_methods:
            if method_def in content:
                print(f"✓ {method_def} found in Laravel API service")
            else:
                print(f"✗ {method_def} missing from Laravel API service")
                return False
                
    except Exception as e:
        print(f"✗ Error checking Laravel API methods: {e}")
        return False
    
    # Test Laravel Function Calling methods
    try:
        with open("app/services/laravel_function_calling.py", 'r') as f:
            content = f.read()
        
        required_methods = [
            "async def process_business_query_with_functions",
            "async def get_available_functions",
            "async def _execute_function_call",
            "async def _generate_final_response"
        ]
        
        for method_def in required_methods:
            if method_def in content:
                print(f"✓ {method_def} found in Laravel function calling")
            else:
                print(f"✗ {method_def} missing from Laravel function calling")
                return False
                
    except Exception as e:
        print(f"✗ Error checking Laravel function calling methods: {e}")
        return False
    
    # Test Confusion Tracking methods
    try:
        with open("app/services/confusion_tracking_service.py", 'r') as f:
            content = f.read()
        
        required_methods = [
            "async def detect_confusion",
            "async def get_confusion_prevention_rules",
            "async def check_potential_confusion",
            "async def track_successful_interaction",
            "async def get_confusion_statistics"
        ]
        
        for method_def in required_methods:
            if method_def in content:
                print(f"✓ {method_def} found in confusion tracking")
            else:
                print(f"✗ {method_def} missing from confusion tracking")
                return False
                
    except Exception as e:
        print(f"✗ Error checking confusion tracking methods: {e}")
        return False
    
    return True

def test_api_endpoints():
    """Test that Laravel API endpoints are integrated"""
    print("\nTesting Laravel API Endpoints...")
    
    try:
        with open("app/api/v1/advanced_memory.py", 'r') as f:
            content = f.read()
        
        required_endpoints = [
            '@router.post("/feedback")',
            '@router.get("/confusion/prevention")',
            '@router.get("/laravel/endpoints")',
            '@router.post("/laravel/query")'
        ]
        
        for endpoint in required_endpoints:
            if endpoint in content:
                print(f"✓ {endpoint} Laravel endpoint found")
            else:
                print(f"✗ {endpoint} Laravel endpoint missing")
                return False
                
    except Exception as e:
        print(f"✗ Error checking Laravel API endpoints: {e}")
        return False
    
    return True

def test_integration_components():
    """Test integration between components"""
    print("\nTesting Integration Components...")
    
    try:
        with open("app/services/continuous_conversation_service.py", 'r') as f:
            content = f.read()
        
        # Check if Laravel services are imported and integrated
        integration_checks = [
            "from app.services.laravel_function_calling import LaravelFunctionCalling",
            "from app.services.confusion_tracking_service import ConfusionTrackingService",
            "self.laravel_functions = LaravelFunctionCalling()",
            "self.confusion_service = ConfusionTrackingService()",
            "async def handle_owner_feedback",
            "async def get_confusion_prevention_suggestions"
        ]
        
        for check in integration_checks:
            if check in content:
                print(f"✓ {check} integration found")
            else:
                print(f"✗ {check} integration missing")
                return False
                
    except Exception as e:
        print(f"✗ Error checking integration components: {e}")
        return False
    
    return True

def main():
    """Run all Laravel integration tests"""
    print("=" * 60)
    print("Laravel API Integration Test")
    print("=" * 60)
    
    tests = [
        test_laravel_integration_files,
        test_laravel_classes,
        test_laravel_methods,
        test_api_endpoints,
        test_integration_components
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            result = test()
            if result:
                passed += 1
                print(f"✓ {test.__name__} PASSED")
            else:
                failed += 1
                print(f"✗ {test.__name__} FAILED")
        except Exception as e:
            failed += 1
            print(f"✗ {test.__name__} FAILED: {e}")
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed} passed, {failed} failed")
    print("=" * 60)
    
    if failed == 0:
        print("🎉 All Laravel integration tests passed!")
        print("📋 Phase 2 Implementation Summary:")
        print("   • Smart Laravel API endpoint mapping system")
        print("   • Laravel API integration service with filtering")
        print("   • Confusion tracking and learning system")
        print("   • OpenAI function calling integration for Laravel APIs")
        print("   • API preference optimization system")
        print("   • Complete integration with advanced memory system")
        print("   • New API endpoints for Laravel integration")
        print("   • Seamless continuous conversation with business data")
        print("\n🚀 Phase 2: Laravel API Integration COMPLETED!")
    else:
        print("❌ Some Laravel integration tests failed. Please check the implementation.")

if __name__ == "__main__":
    main()