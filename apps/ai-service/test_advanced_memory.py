#!/usr/bin/env python3
"""
Test script for the Advanced Memory System

This script tests the basic functionality of the advanced memory system
without requiring a full server setup.
"""

import asyncio
import json
from datetime import datetime
from app.models.advanced_memory import (
    BusinessMemoryDocument, ConversationMessage, MessageRole, MessageType
)

async def test_memory_models():
    """Test the memory models"""
    print("Testing Advanced Memory Models...")
    
    # Test creating a memory document
    memory_doc = BusinessMemoryDocument(user_id="test_user_123")
    print(f"✓ Created memory document for user: {memory_doc.user_id}")
    
    # Test adding a message
    message = ConversationMessage(
        role=MessageRole.USER,
        content="What are my sales this month?",
        message_type=MessageType.TEXT,
        intent="sales_analytics"
    )
    
    memory_doc.short_memory.current_conversation.append(message)
    memory_doc.short_memory.message_count += 1
    
    print(f"✓ Added message to short memory: {message.content}")
    
    # Test serialization
    try:
        serialized = memory_doc.dict()
        print(f"✓ Memory document serialized successfully")
        print(f"  - Short memory messages: {len(serialized['short_memory']['current_conversation'])}")
        print(f"  - Business priorities: {serialized['business_settings']['business_priorities']}")
    except Exception as e:
        print(f"✗ Serialization failed: {e}")
        return False
    
    # Test JSON serialization
    try:
        json_str = json.dumps(serialized, default=str)
        print(f"✓ Memory document JSON serialized successfully")
        print(f"  - JSON size: {len(json_str)} characters")
    except Exception as e:
        print(f"✗ JSON serialization failed: {e}")
        return False
    
    return True

async def test_memory_context():
    """Test memory context creation"""
    print("\nTesting Memory Context...")
    
    try:
        from app.models.advanced_memory import MemoryContext, ShortMemory, BusinessSettings, OwnerPersonality, Notes, BusinessHours
        
        # Create memory context
        context = MemoryContext(
            short_memory=ShortMemory(),
            long_memory=[],
            business_settings=BusinessSettings(),
            owner_personality=OwnerPersonality(),
            notes=Notes(),
            business_hours=BusinessHours()
        )
        
        print(f"✓ Created memory context successfully")
        
        # Test context dictionary conversion
        context_dict = context.to_context_dict()
        print(f"✓ Context converted to dictionary")
        print(f"  - Context keys: {list(context_dict.keys())}")
        
        return True
        
    except Exception as e:
        print(f"✗ Memory context test failed: {e}")
        return False

async def test_imports():
    """Test that all imports work correctly"""
    print("\nTesting Imports...")
    
    try:
        # Test advanced memory service import
        from app.services.advanced_memory_service import AdvancedBusinessMemoryManager
        print("✓ Advanced memory service imported successfully")
        
        # Test continuous conversation service import
        from app.services.continuous_conversation_service import ContinuousConversationManager
        print("✓ Continuous conversation service imported successfully")
        
        # Test API router import
        from app.api.v1.advanced_memory import router
        print("✓ Advanced memory API router imported successfully")
        
        return True
        
    except Exception as e:
        print(f"✗ Import test failed: {e}")
        return False

async def main():
    """Run all tests"""
    print("=" * 60)
    print("Advanced Memory System Test Suite")
    print("=" * 60)
    
    tests = [
        test_memory_models,
        test_memory_context,
        test_imports
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            result = await test()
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
        print("🎉 All tests passed! Advanced Memory System is ready.")
    else:
        print("❌ Some tests failed. Please check the implementation.")

if __name__ == "__main__":
    asyncio.run(main())