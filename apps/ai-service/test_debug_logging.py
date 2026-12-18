#!/usr/bin/env python3
"""
Test Script: Debug Logging for AI Functions

This script tests the comprehensive debug logging added to the AI service
and Laravel integration to understand inventory and email function issues.
"""

import asyncio
import logging
import sys
from datetime import datetime

# Configure logging to see debug messages
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('debug_test.log')
    ]
)

logger = logging.getLogger(__name__)

async def test_inventory_function():
    """Test the inventory checking function with debug logging"""
    logger.info("🧪 === TESTING INVENTORY FUNCTION ===")
    
    try:
        from app.services.ai_service import AIService
        from app.services.laravel_integration import laravel_client
        
        # Test direct Laravel integration first
        logger.info("📝 Testing Laravel inventory check directly...")
        
        # Test with a common product slug
        test_product_slug = "test-product-1"
        result = await laravel_client.check_inventory(test_product_slug)
        
        logger.info(f"✅ Direct Laravel inventory result: {result}")
        
        # Test through AI service
        logger.info("📝 Testing inventory through AI service...")
        
        ai_service = AIService()
        
        # Simulate AI function call for inventory
        from types import SimpleNamespace
        
        mock_function_call = SimpleNamespace()
        mock_function_call.name = "check_product_availability"
        mock_function_call.arguments = '{"product_slug": "test-product-1"}'
        
        ai_result = await ai_service._execute_function_call(mock_function_call, "test_user_123")
        
        logger.info(f"✅ AI service inventory result: {ai_result}")
        
        return ai_result
        
    except Exception as e:
        logger.error(f"❌ Inventory test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

async def test_email_function():
    """Test the email sending function with debug logging"""
    logger.info("🧪 === TESTING EMAIL FUNCTION ===")
    
    try:
        from app.services.ai_service import AIService
        from app.services.laravel_integration import laravel_client
        
        # Test direct Laravel integration first
        logger.info("📝 Testing Laravel email campaign directly...")
        
        test_campaign_data = {
            "target_type": "specific_emails",
            "specific_emails": ["test@example.com"],
            "subject": "Test Email Campaign",
            "body": "This is a test email from the AI system",
            "include_coupon": False
        }
        
        result = await laravel_client.send_email_campaign(test_campaign_data)
        
        logger.info(f"✅ Direct Laravel email result: {result}")
        
        # Test through AI service
        logger.info("📝 Testing email through AI service...")
        
        ai_service = AIService()
        
        # Simulate AI function call for email
        from types import SimpleNamespace
        
        mock_function_call = SimpleNamespace()
        mock_function_call.name = "send_marketing_email"
        mock_function_call.arguments = '{"target_segment": "specific_emails", "specific_emails": ["test@example.com"], "subject": "AI Test Email", "message": "This is a test email sent through AI"}'
        
        ai_result = await ai_service._execute_function_call(mock_function_call, "test_user_123")
        
        logger.info(f"✅ AI service email result: {ai_result}")
        
        return ai_result
        
    except Exception as e:
        logger.error(f"❌ Email test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

async def test_ai_message_processing():
    """Test full AI message processing with debug logging"""
    logger.info("🧪 === TESTING FULL AI MESSAGE PROCESSING ===")
    
    try:
        from app.services.ai_service import AIService
        
        ai_service = AIService()
        
        # Test inventory-related message
        logger.info("📝 Testing inventory query...")
        
        inventory_response = await ai_service.process_user_message(
            user_id="test_user_123",
            message="What is the inventory level for test-product-1?",
            conversation_id="test_conv_123"
        )
        
        logger.info(f"✅ AI inventory response: {inventory_response.content[:200]}...")
        
        # Test email-related message
        logger.info("📝 Testing email query...")
        
        email_response = await ai_service.process_user_message(
            user_id="test_user_123", 
            message="Can you send an email to test@example.com about our latest products?",
            conversation_id="test_conv_123"
        )
        
        logger.info(f"✅ AI email response: {email_response.content[:200]}...")
        
        return {
            "inventory_response": inventory_response.content,
            "email_response": email_response.content
        }
        
    except Exception as e:
        logger.error(f"❌ AI message processing test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

async def run_all_tests():
    """Run all debug tests"""
    logger.info("🚀 STARTING DEBUG LOGGING TESTS")
    logger.info("=" * 50)
    
    results = {}
    
    # Test 1: Inventory Function
    results['inventory'] = await test_inventory_function()
    logger.info("=" * 50)
    
    # Test 2: Email Function  
    results['email'] = await test_email_function()
    logger.info("=" * 50)
    
    # Test 3: Full AI Processing
    results['ai_processing'] = await test_ai_message_processing()
    logger.info("=" * 50)
    
    # Summary
    logger.info("🎯 TEST SUMMARY:")
    logger.info(f"Inventory Test: {'✅ PASSED' if not results['inventory'].get('error') else '❌ FAILED'}")
    logger.info(f"Email Test: {'✅ PASSED' if not results['email'].get('error') else '❌ FAILED'}")
    logger.info(f"AI Processing Test: {'✅ PASSED' if not results['ai_processing'].get('error') else '❌ FAILED'}")
    
    logger.info("🔍 Check debug_test.log for detailed debug information")
    
    return results

def main():
    """Main entry point"""
    logger.info("🧪 DEBUG LOGGING TEST SCRIPT")
    logger.info(f"📅 Started at: {datetime.now()}")
    
    try:
        results = asyncio.run(run_all_tests())
        logger.info("🎉 Debug logging tests completed!")
        return results
    except Exception as e:
        logger.error(f"❌ Test script failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

if __name__ == "__main__":
    main()