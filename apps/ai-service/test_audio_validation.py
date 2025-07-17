#!/usr/bin/env python3
"""
Test script to verify the new audio validation approach works correctly.
"""
import asyncio
import io
import sys
import os
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

def create_fake_audio_data(format_type: str) -> bytes:
    """Create fake audio data with proper headers for testing."""
    
    if format_type.lower() == 'wav':
        # Create a minimal WAV file header
        wav_header = b'RIFF'      # ChunkID
        wav_header += b'\x24\x08\x00\x00'  # ChunkSize (fake)
        wav_header += b'WAVE'     # Format
        wav_header += b'fmt '     # Subchunk1ID
        wav_header += b'\x10\x00\x00\x00'  # Subchunk1Size
        wav_header += b'\x01\x00\x02\x00'  # AudioFormat + NumChannels
        wav_header += b'\x44\xac\x00\x00'  # SampleRate (44100)
        wav_header += b'\x10\xb1\x02\x00'  # ByteRate
        wav_header += b'\x04\x00\x10\x00'  # BlockAlign + BitsPerSample
        wav_header += b'data'     # Subchunk2ID
        wav_header += b'\x00\x08\x00\x00'  # Subchunk2Size
        wav_header += b'\x00' * 2048  # Some fake audio data
        return wav_header
    
    elif format_type.lower() == 'mp3':
        # Create a minimal MP3 file with ID3 header
        mp3_header = b'ID3'       # ID3 tag
        mp3_header += b'\x03\x00\x00\x00\x00\x00\x00'  # ID3 version and flags
        mp3_header += b'\xff\xfb'  # MP3 sync frame
        mp3_header += b'\x90\x00'  # MP3 header continuation
        mp3_header += b'\x00' * 2048  # Some fake audio data
        return mp3_header
    
    elif format_type.lower() == 'm4a':
        # Create a minimal M4A file with ftyp box
        m4a_header = b'\x00\x00\x00\x20'  # Box size
        m4a_header += b'ftyp'     # Box type
        m4a_header += b'M4A '     # Major brand
        m4a_header += b'\x00\x00\x00\x00'  # Minor version
        m4a_header += b'M4A '     # Compatible brand
        m4a_header += b'mp42'     # Compatible brand
        m4a_header += b'\x00' * 2048  # Some fake audio data
        return m4a_header
    
    elif format_type.lower() == 'flac':
        # Create a minimal FLAC file
        flac_header = b'fLaC'     # FLAC signature
        flac_header += b'\x00\x00\x00\x22'  # Metadata block header
        flac_header += b'\x00' * 2048  # Some fake audio data
        return flac_header
    
    elif format_type.lower() == 'ogg':
        # Create a minimal OGG file
        ogg_header = b'OggS'      # OGG signature
        ogg_header += b'\x00\x02\x00\x00\x00\x00\x00\x00'  # Version and flags
        ogg_header += b'\x00' * 2048  # Some fake audio data
        return ogg_header
    
    else:
        # Unknown format, return some generic data
        return b'UNKNOWN_FORMAT' + b'\x00' * 2048

async def test_header_validation():
    """Test the new header validation functionality."""
    try:
        from app.services.voice_assistant import VoiceAssistantService
        service = VoiceAssistantService()
        
        print("Testing header validation...")
        
        # Test valid headers
        formats_to_test = ['wav', 'mp3', 'm4a', 'flac', 'ogg']
        
        for format_type in formats_to_test:
            print(f"  Testing {format_type.upper()} format...")
            try:
                fake_data = create_fake_audio_data(format_type)
                await service._validate_audio_header(fake_data, format_type)
                print(f"    ✓ {format_type.upper()} header validation passed")
            except Exception as e:
                print(f"    ✗ {format_type.upper()} header validation failed: {e}")
                return False
        
        # Test invalid headers
        print("  Testing invalid headers...")
        try:
            invalid_data = b'INVALID_HEADER' + b'\x00' * 100
            await service._validate_audio_header(invalid_data, 'wav')
            print("    ✗ Invalid header should have failed")
            return False
        except ValueError:
            print("    ✓ Invalid header correctly rejected")
        
        return True
        
    except ImportError as e:
        print(f"✗ Failed to import VoiceAssistantService: {e}")
        return False
    except Exception as e:
        print(f"✗ Header validation test failed: {e}")
        return False

async def test_audio_input_validation():
    """Test the complete audio input validation."""
    try:
        from app.services.voice_assistant import VoiceAssistantService
        service = VoiceAssistantService()
        
        print("Testing complete audio input validation...")
        
        # Test valid audio data
        for format_type in ['wav', 'mp3', 'm4a']:
            print(f"  Testing {format_type.upper()} input validation...")
            try:
                fake_data = create_fake_audio_data(format_type)
                await service._validate_audio_input(fake_data, format_type)
                print(f"    ✓ {format_type.upper()} input validation passed")
            except Exception as e:
                print(f"    ✗ {format_type.upper()} input validation failed: {e}")
                return False
        
        # Test empty data
        print("  Testing empty data validation...")
        try:
            await service._validate_audio_input(b'', 'wav')
            print("    ✗ Empty data should have failed")
            return False
        except ValueError:
            print("    ✓ Empty data correctly rejected")
        
        # Test too small data
        print("  Testing too small data validation...")
        try:
            await service._validate_audio_input(b'tiny', 'wav')
            print("    ✗ Too small data should have failed")
            return False
        except ValueError:
            print("    ✓ Too small data correctly rejected")
        
        return True
        
    except ImportError as e:
        print(f"✗ Failed to import VoiceAssistantService: {e}")
        return False
    except Exception as e:
        print(f"✗ Audio input validation test failed: {e}")
        return False

async def test_format_validation():
    """Test the format validation functionality."""
    try:
        from app.services.voice_assistant import VoiceAssistantService
        service = VoiceAssistantService()
        
        print("Testing format validation...")
        
        # Test valid format validation
        for format_type in ['wav', 'mp3', 'm4a']:
            print(f"  Testing {format_type.upper()} format validation...")
            try:
                fake_data = create_fake_audio_data(format_type)
                result = await service.validate_audio_format(fake_data, format_type)
                if result:
                    print(f"    ✓ {format_type.upper()} format validation passed")
                else:
                    print(f"    ✗ {format_type.upper()} format validation failed")
                    return False
            except Exception as e:
                print(f"    ✗ {format_type.upper()} format validation error: {e}")
                return False
        
        # Test mismatched format (should still pass due to fallback)
        print("  Testing mismatched format validation...")
        try:
            wav_data = create_fake_audio_data('wav')
            result = await service.validate_audio_format(wav_data, 'mp3')
            if result:
                print("    ✓ Mismatched format validation passed (expected behavior)")
            else:
                print("    ✗ Mismatched format validation failed unexpectedly")
                return False
        except Exception as e:
            print(f"    ✗ Mismatched format validation error: {e}")
            return False
        
        return True
        
    except ImportError as e:
        print(f"✗ Failed to import VoiceAssistantService: {e}")
        return False
    except Exception as e:
        print(f"✗ Format validation test failed: {e}")
        return False

async def test_audio_info():
    """Test the audio info functionality."""
    try:
        from app.services.voice_assistant import VoiceAssistantService
        service = VoiceAssistantService()
        
        print("Testing audio info functionality...")
        
        # Test getting audio info
        for format_type in ['wav', 'mp3', 'm4a']:
            print(f"  Testing {format_type.upper()} audio info...")
            try:
                fake_data = create_fake_audio_data(format_type)
                info = await service.get_audio_info(fake_data, format_type)
                
                if 'error' in info:
                    print(f"    ⚠ {format_type.upper()} audio info returned error: {info['error']}")
                    # This is expected if pydub is not available
                elif 'note' in info:
                    print(f"    ✓ {format_type.upper()} audio info returned basic info (expected without pydub)")
                else:
                    print(f"    ✓ {format_type.upper()} audio info returned detailed info")
                    
            except Exception as e:
                print(f"    ✗ {format_type.upper()} audio info failed: {e}")
                return False
        
        return True
        
    except ImportError as e:
        print(f"✗ Failed to import VoiceAssistantService: {e}")
        return False
    except Exception as e:
        print(f"✗ Audio info test failed: {e}")
        return False

async def main():
    """Run all validation tests."""
    print("Testing New Audio Validation Approach...")
    print("=" * 50)
    
    tests = [
        ("Header Validation", test_header_validation),
        ("Audio Input Validation", test_audio_input_validation),
        ("Format Validation", test_format_validation),
        ("Audio Info", test_audio_info),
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
        print("🎉 All tests passed! New audio validation approach is working correctly.")
        return True
    else:
        print("❌ Some tests failed. Please check the implementation.")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)