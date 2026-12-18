#!/usr/bin/env python3
"""
Test Script: Laravel Integration Debug

This script tests the Laravel integration directly to understand
inventory and email function issues without OpenAI dependencies.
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
        logging.FileHandler('laravel_debug_test.log')
    ]
)

logger = logging.getLogger(__name__)

async def test_laravel_inventory():
    """Test the Laravel inventory checking function"""
    logger.info("🧪 === TESTING LARAVEL INVENTORY FUNCTION ===")
    
    try:
        from app.services.laravel_integration import laravel_client
        
        # Test with a common product slug
        test_product_slug = "test-product-1"
        logger.info(f"📝 Testing inventory for product: {test_product_slug}")
        
        result = await laravel_client.check_inventory(test_product_slug)
        
        logger.info(f"✅ Laravel inventory result: {result}")
        logger.info(f"✅ Result type: {type(result)}")
        
        # Check if it's an error response
        if isinstance(result, dict):
            if 'error' in result:
                logger.error(f"❌ Error in inventory result: {result['error']}")
            else:
                logger.info(f"✅ Inventory check successful")
        
        return result
        
    except Exception as e:
        logger.error(f"❌ Laravel inventory test failed: {str(e)}")
        logger.error(f"❌ Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

async def test_laravel_email():
    """Test the Laravel email sending function"""
    logger.info("🧪 === TESTING LARAVEL EMAIL FUNCTION ===")
    
    try:
        from app.services.laravel_integration import laravel_client
        
        # Test campaign data
        test_campaign_data = {
            "target_type": "specific_emails",
            "specific_emails": ["test@example.com"],
            "subject": "Test Email Campaign",
            "body": "This is a test email from the AI system",
            "include_coupon": False
        }
        
        logger.info(f"📝 Testing email campaign: {test_campaign_data}")
        
        result = await laravel_client.send_email_campaign(test_campaign_data)
        
        logger.info(f"✅ Laravel email result: {result}")
        logger.info(f"✅ Result type: {type(result)}")
        
        # Check if it's an error response
        if isinstance(result, dict):
            if 'error' in result:
                logger.error(f"❌ Error in email result: {result['error']}")
            else:
                logger.info(f"✅ Email campaign successful")
        
        return result
        
    except Exception as e:
        logger.error(f"❌ Laravel email test failed: {str(e)}")
        logger.error(f"❌ Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

async def test_laravel_connection():
    """Test basic Laravel connection"""
    logger.info("🧪 === TESTING LARAVEL CONNECTION ===")
    
    try:
        from app.services.laravel_integration import laravel_client
        
        # Test basic connection health
        logger.info("📝 Testing Laravel connection health...")
        
        result = await laravel_client.health_check()
        
        logger.info(f"✅ Laravel health check result: {result}")
        
        return result
        
    except Exception as e:
        logger.error(f"❌ Laravel connection test failed: {str(e)}")
        logger.error(f"❌ Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

async def test_laravel_settings():
    """Test Laravel client settings"""
    logger.info("🧪 === TESTING LARAVEL SETTINGS ===")
    
    try:
        from app.services.laravel_integration import laravel_client
        from app.config.settings_simple import settings
        
        logger.info(f"📝 Laravel base URL: {settings.LARAVEL_BASE_URL}")
        logger.info(f"📝 Laravel service token: {settings.LARAVEL_SERVICE_TOKEN}")
        logger.info(f"📝 Laravel timeout: {settings.LARAVEL_TIMEOUT}")
        
        logger.info(f"📝 Client base URL: {laravel_client.base_url}")
        logger.info(f"📝 Client service token: {laravel_client.service_token}")
        logger.info(f"📝 Client timeout: {laravel_client.timeout}")
        logger.info(f"📝 Client use_fallback: {laravel_client.use_fallback}")
        logger.info(f"📝 Client max_retries: {laravel_client.max_retries}")
        
        return {
            "base_url": laravel_client.base_url,
            "service_token": laravel_client.service_token,
            "timeout": laravel_client.timeout,
            "use_fallback": laravel_client.use_fallback,
            "max_retries": laravel_client.max_retries
        }
        
    except Exception as e:
        logger.error(f"❌ Laravel settings test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

async def run_all_tests():
    """Run all Laravel integration tests"""
    logger.info("🚀 STARTING LARAVEL INTEGRATION TESTS")
    logger.info("=" * 50)
    
    results = {}
    
    # Test 1: Laravel Settings
    results['settings'] = await test_laravel_settings()
    logger.info("=" * 50)
    
    # Test 2: Laravel Connection
    results['connection'] = await test_laravel_connection()
    logger.info("=" * 50)
    
    # Test 3: Laravel Inventory
    results['inventory'] = await test_laravel_inventory()
    logger.info("=" * 50)
    
    # Test 4: Laravel Email
    results['email'] = await test_laravel_email()
    logger.info("=" * 50)
    
    # Summary
    logger.info("🎯 TEST SUMMARY:")
    logger.info(f"Settings Test: {'✅ PASSED' if not results['settings'].get('error') else '❌ FAILED'}")
    logger.info(f"Connection Test: {'✅ PASSED' if not results['connection'].get('error') else '❌ FAILED'}")
    logger.info(f"Inventory Test: {'✅ PASSED' if not results['inventory'].get('error') else '❌ FAILED'}")
    logger.info(f"Email Test: {'✅ PASSED' if not results['email'].get('error') else '❌ FAILED'}")
    
    logger.info("🔍 Check laravel_debug_test.log for detailed debug information")
    
    return results

def main():
    """Main entry point"""
    logger.info("🧪 LARAVEL INTEGRATION TEST SCRIPT")
    logger.info(f"📅 Started at: {datetime.now()}")
    
    try:
        results = asyncio.run(run_all_tests())
        logger.info("🎉 Laravel integration tests completed!")
        return results
    except Exception as e:
        logger.error(f"❌ Test script failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

if __name__ == "__main__":
    main()