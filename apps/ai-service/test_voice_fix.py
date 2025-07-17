#!/usr/bin/env python3
"""
Test script to verify voice assistant fixes work correctly.
"""
import asyncio
import io
import sys
import os
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from app.services.voice_assistant import VoiceAssistantService
    print("✓ Successfully imported VoiceAssistantService")
except ImportError as e:
    print(f"✗ Failed to import VoiceAssistantService: {e}")
    sys.exit(1)

async def test_voice_assistant_initialization():
    """Test that the voice assistant can be initialized without errors."""
    try:
        service = VoiceAssistantService()
        print("✓ VoiceAssistantService initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Failed to initialize VoiceAssistantService: {e}")
        return False

async def test_audio_validation():
    """Test audio validation with BytesIO approach."""
    try:
        service = VoiceAssistantService()
        
        # Create a simple test audio data (this would normally be real audio)
        test_audio = b"fake audio data for testing"
        
        # Test audio validation - this should fail gracefully
        try:
            await service._validate_audio_input(test_audio, "wav")
            print("✗ Audio validation should have failed for fake data")
            return False
        except ValueError as e:
            print(f"✓ Audio validation correctly rejected fake data: {e}")
            return True
        except Exception as e:
            print(f"✗ Audio validation failed with unexpected error: {e}")
            return False
            
    except Exception as e:
        print(f"✗ Failed to test audio validation: {e}")
        return False

async def test_available_voices():
    """Test that available voices can be retrieved."""
    try:
        service = VoiceAssistantService()
        voices = await service.get_available_voices()
        
        if voices and len(voices) > 0:
            print(f"✓ Retrieved {len(voices)} available voices")
            for voice in voices:
                print(f"  - {voice['name']}: {voice['description']}")
            return True
        else:
            print("✗ No voices available")
            return False
            
    except Exception as e:
        print(f"✗ Failed to get available voices: {e}")
        return False

async def main():
    """Run all tests."""
    print("Testing Voice Assistant Fixes...")
    print("=" * 50)
    
    tests = [
        ("Voice Assistant Initialization", test_voice_assistant_initialization),
        ("Audio Validation", test_audio_validation),
        ("Available Voices", test_available_voices),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\nRunning: {test_name}")
        print("-" * 30)
        try:
            if await test_func():
                passed += 1
                print(f"✓ {test_name} PASSED")
            else:
                print(f"✗ {test_name} FAILED")
        except Exception as e:
            print(f"✗ {test_name} FAILED with error: {e}")
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Voice assistant fixes are working correctly.")
        return True
    else:
        print("❌ Some tests failed. Please check the implementation.")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)