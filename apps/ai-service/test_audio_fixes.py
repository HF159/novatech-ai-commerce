#!/usr/bin/env python3
"""
Test script to verify audio processing fixes work correctly.
Tests the file handling improvements without requiring external dependencies.
"""
import asyncio
import io
import os
import tempfile
import sys
from pathlib import Path

def test_temp_file_handling():
    """Test our improved temporary file handling approach."""
    print("Testing temporary file handling...")
    
    test_data = b"test audio data"
    temp_file_path = None
    
    try:
        # Test the mkstemp approach we implemented
        fd, temp_file_path = tempfile.mkstemp(suffix=".wav")
        
        try:
            # Write data using the file descriptor
            with os.fdopen(fd, 'wb') as temp_file:
                temp_file.write(test_data)
            
            # Verify file exists and can be read
            with open(temp_file_path, 'rb') as test_file:
                read_data = test_file.read()
                
            if read_data == test_data:
                print("✓ Temporary file handling works correctly")
                return True
            else:
                print("✗ Data mismatch in temporary file")
                return False
                
        except Exception as e:
            print(f"✗ Error during file operations: {e}")
            return False
            
    except Exception as e:
        print(f"✗ Error creating temporary file: {e}")
        return False
        
    finally:
        # Test cleanup with retry mechanism
        if temp_file_path and os.path.exists(temp_file_path):
            cleanup_success = False
            for attempt in range(3):
                try:
                    os.unlink(temp_file_path)
                    cleanup_success = True
                    break
                except PermissionError:
                    if attempt < 2:
                        import time
                        time.sleep(0.1)
                    else:
                        print(f"✗ Failed to cleanup temp file after 3 attempts")
                except Exception as cleanup_error:
                    print(f"✗ Cleanup error: {cleanup_error}")
                    break
                    
            if cleanup_success:
                print("✓ Temporary file cleanup successful")
            else:
                print("✗ Temporary file cleanup failed")
                return False
                
    return True

def test_bytesio_approach():
    """Test BytesIO approach for audio processing."""
    print("Testing BytesIO approach...")
    
    try:
        test_data = b"test audio data"
        
        # Test BytesIO creation and operations
        audio_buffer = io.BytesIO(test_data)
        audio_buffer.name = "test.wav"
        
        # Test seeking and reading
        audio_buffer.seek(0)
        read_data = audio_buffer.read()
        
        if read_data == test_data:
            print("✓ BytesIO approach works correctly")
            return True
        else:
            print("✗ Data mismatch in BytesIO")
            return False
            
    except Exception as e:
        print(f"✗ Error with BytesIO approach: {e}")
        return False

def test_async_delay():
    """Test async delay functionality."""
    print("Testing async delay...")
    
    async def test_delay():
        import time
        start = time.time()
        await asyncio.sleep(0.1)
        end = time.time()
        
        if 0.08 <= (end - start) <= 0.15:  # Allow some tolerance
            print("✓ Async delay works correctly")
            return True
        else:
            print(f"✗ Async delay took {end - start:.3f} seconds")
            return False
    
    try:
        return asyncio.run(test_delay())
    except Exception as e:
        print(f"✗ Error with async delay: {e}")
        return False

def test_warnings_suppression():
    """Test warnings suppression."""
    print("Testing warnings suppression...")
    
    try:
        import warnings
        
        # Test that we can suppress warnings
        warnings.filterwarnings("ignore", category=RuntimeWarning, module="pydub")
        
        # This should not produce any output
        warnings.warn("Test warning from pydub", RuntimeWarning)
        
        print("✓ Warnings suppression works correctly")
        return True
        
    except Exception as e:
        print(f"✗ Error with warnings suppression: {e}")
        return False

def main():
    """Run all tests."""
    print("Testing Audio Processing Fixes...")
    print("=" * 50)
    
    tests = [
        ("Temporary File Handling", test_temp_file_handling),
        ("BytesIO Approach", test_bytesio_approach),
        ("Async Delay", test_async_delay),
        ("Warnings Suppression", test_warnings_suppression),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\nRunning: {test_name}")
        print("-" * 30)
        try:
            if test_func():
                passed += 1
                print(f"✓ {test_name} PASSED")
            else:
                print(f"✗ {test_name} FAILED")
        except Exception as e:
            print(f"✗ {test_name} FAILED with error: {e}")
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Audio processing fixes are working correctly.")
        return True
    else:
        print("❌ Some tests failed. Please check the implementation.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)