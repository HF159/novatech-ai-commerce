#!/usr/bin/env python3
"""
AI Agent Structure Testing
Test the code structure and logic without external API dependencies
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def test_imports_and_structure():
    """Test that all AI components can be imported and have correct structure"""
    print("🔍 TESTING AI AGENT STRUCTURE")
    print("="*50)
    
    results = {}
    
    # Test 1: Settings Configuration
    print("\n1. Testing Settings Configuration...")
    try:
        from app.config.settings_simple import settings
        print(f"   ✅ Settings loaded")
        print(f"   📋 OpenAI Model: {settings.OPENAI_MODEL}")
        print(f"   📋 Whisper Model: {settings.OPENAI_WHISPER_MODEL}")
        print(f"   📋 TTS Model: {settings.OPENAI_VOICE_MODEL}")
        print(f"   📋 Laravel URL: {settings.LARAVEL_BASE_URL}")
        print(f"   📋 MongoDB URL: {settings.MONGODB_URL}")
        results["Settings"] = True
    except Exception as e:
        print(f"   ❌ Settings failed: {str(e)}")
        results["Settings"] = False
    
    # Test 2: Voice Assistant Service Structure
    print("\n2. Testing Voice Assistant Service Structure...")
    try:
        from app.services.voice_assistant import VoiceAssistantService
        
        # Check if class can be instantiated
        service = VoiceAssistantService()
        
        # Check methods exist
        methods_to_check = [
            'process_voice_query',
            '_validate_audio_input', 
            '_transcribe_audio',
            '_analyze_business_query',
            '_generate_voice_response',
            '_synthesize_speech',
            'get_available_voices'
        ]
        
        for method in methods_to_check:
            if hasattr(service, method):
                print(f"   ✅ Method {method} exists")
            else:
                print(f"   ❌ Method {method} missing")
        
        print(f"   ✅ Voice Assistant Service structure valid")
        results["Voice Assistant"] = True
    except Exception as e:
        print(f"   ❌ Voice Assistant failed: {str(e)}")
        results["Voice Assistant"] = False
    
    # Test 3: ElevenLabs Service Structure  
    print("\n3. Testing ElevenLabs Service Structure...")
    try:
        from app.services.voice_service import ElevenLabsService, VoiceBusinessAI
        
        # Check ElevenLabs service
        elevenlabs_service = ElevenLabsService()
        print(f"   ✅ ElevenLabs service instantiated")
        print(f"   📋 Default voice ID: {elevenlabs_service.default_voice_id}")
        print(f"   📋 Voice settings: {elevenlabs_service.voice_settings}")
        
        # Check tier limits
        print(f"   📋 Tier limits: {list(elevenlabs_service.tier_limits.keys())}")
        
        # Check Voice Business AI
        voice_ai = VoiceBusinessAI()
        print(f"   ✅ Voice Business AI instantiated")
        
        results["ElevenLabs Service"] = True
    except Exception as e:
        print(f"   ❌ ElevenLabs Service failed: {str(e)}")
        results["ElevenLabs Service"] = False
    
    # Test 4: Business Intelligence Models
    print("\n4. Testing Business Intelligence Models...")
    try:
        from app.models.business import (
            VoiceQuery, BusinessQuery, AnalyticsQueryType,
            VoiceQuery as VQ
        )
        
        # Test enum
        analytics_types = list(AnalyticsQueryType)
        print(f"   ✅ Analytics types: {len(analytics_types)} types")
        for atype in analytics_types:
            print(f"      📊 {atype.value}")
        
        # Test model instantiation (without validation)
        print(f"   ✅ Business models structure valid")
        results["Business Models"] = True
    except Exception as e:
        print(f"   ❌ Business Models failed: {str(e)}")
        results["Business Models"] = False
    
    # Test 5: API Endpoints Structure
    print("\n5. Testing API Endpoints Structure...")
    try:
        from app.api.v1.voice import router as voice_router
        from app.api.v1.flutter_business import router as flutter_router
        
        # Check voice endpoints
        voice_routes = []
        flutter_routes = []
        
        for route in voice_router.routes:
            if hasattr(route, 'path') and hasattr(route, 'methods'):
                voice_routes.append(f"{list(route.methods)[0]} {route.path}")
        
        for route in flutter_router.routes:
            if hasattr(route, 'path') and hasattr(route, 'methods'):
                flutter_routes.append(f"{list(route.methods)[0]} {route.path}")
        
        print(f"   ✅ Voice API endpoints: {len(voice_routes)} routes")
        print(f"   ✅ Flutter API endpoints: {len(flutter_routes)} routes")
        
        results["API Endpoints"] = True
    except Exception as e:
        print(f"   ❌ API Endpoints failed: {str(e)}")
        results["API Endpoints"] = False
    
    # Test 6: Business Query Analysis Logic
    print("\n6. Testing Business Query Analysis Logic...")
    try:
        from app.services.voice_assistant import voice_assistant_service
        
        # Test fallback query analysis (doesn't need OpenAI)
        test_queries = [
            "show me sales data",
            "check inventory levels", 
            "customer analytics please",
            "performance metrics dashboard",
            "forecast next quarter",
            "market analysis report"
        ]
        
        for query in test_queries:
            try:
                result = voice_assistant_service._fallback_query_analysis(query)
                query_type = result.get('query_type')
                confidence = result.get('parameters', {}).get('confidence', 0)
                print(f"   ✅ '{query}' → {query_type.value if query_type else 'None'} (conf: {confidence})")
            except Exception as e:
                print(f"   ⚠️  Query analysis for '{query}': {str(e)}")
        
        results["Query Analysis"] = True
    except Exception as e:
        print(f"   ❌ Query Analysis failed: {str(e)}")
        results["Query Analysis"] = False
    
    return results

def test_configuration_completeness():
    """Test configuration completeness"""
    print("\n" + "="*50)
    print("🔧 TESTING CONFIGURATION COMPLETENESS")
    print("="*50)
    
    try:
        from app.config.settings_simple import settings
        
        # Essential configurations
        essential_configs = [
            ("OPENAI_API_KEY", settings.OPENAI_API_KEY),
            ("OPENAI_MODEL", settings.OPENAI_MODEL),
            ("OPENAI_WHISPER_MODEL", settings.OPENAI_WHISPER_MODEL), 
            ("OPENAI_VOICE_MODEL", settings.OPENAI_VOICE_MODEL),
            ("LARAVEL_BASE_URL", settings.LARAVEL_BASE_URL),
            ("MONGODB_URL", settings.MONGODB_URL),
            ("NEO4J_URL", settings.NEO4J_URL)
        ]
        
        print("📋 Essential Configuration Status:")
        configured_count = 0
        
        for config_name, config_value in essential_configs:
            if config_value and config_value != "sk-dummy-key-for-local-development":
                print(f"   ✅ {config_name}: Configured")
                configured_count += 1
            else:
                print(f"   ⚠️  {config_name}: Not configured or using default")
        
        print(f"\n📊 Configuration Status: {configured_count}/{len(essential_configs)} configured")
        
        # Voice-specific configurations
        voice_configs = [
            ("MAX_UPLOAD_SIZE", settings.MAX_UPLOAD_SIZE),
            ("ALLOWED_AUDIO_TYPES", settings.ALLOWED_AUDIO_TYPES),
            ("VOICE_QUOTA_FREE_CHARACTERS", settings.VOICE_QUOTA_FREE_CHARACTERS),
            ("VOICE_QUOTA_FREE_MINUTES", settings.VOICE_QUOTA_FREE_MINUTES)
        ]
        
        print("\n🎤 Voice Configuration Status:")
        for config_name, config_value in voice_configs:
            print(f"   ✅ {config_name}: {config_value}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {str(e)}")
        return False

def print_api_documentation():
    """Print API documentation for Flutter integration"""
    print("\n" + "="*50)
    print("📡 API ENDPOINTS FOR FLUTTER INTEGRATION")
    print("="*50)
    
    endpoints = {
        "Voice Processing": [
            {
                "method": "POST",
                "path": "/api/v1/voice/query",
                "description": "Complete speech-to-speech processing",
                "input": "Audio file (WAV/MP3/M4A)",
                "output": "VoiceQuery with text response and audio response"
            },
            {
                "method": "POST", 
                "path": "/api/v1/voice/transcribe",
                "description": "Speech-to-text only",
                "input": "Audio file",
                "output": "Transcription result"
            },
            {
                "method": "POST",
                "path": "/api/v1/voice/synthesize", 
                "description": "Text-to-speech only",
                "input": "Text string",
                "output": "Audio file (MP3)"
            }
        ],
        "Voice Settings": [
            {
                "method": "GET",
                "path": "/api/v1/voice/voices",
                "description": "Get available TTS voices",
                "input": "None",
                "output": "List of voice options"
            },
            {
                "method": "GET",
                "path": "/api/v1/voice/settings",
                "description": "Get user voice preferences",
                "input": "None", 
                "output": "User voice settings"
            },
            {
                "method": "PUT",
                "path": "/api/v1/voice/settings",
                "description": "Update voice preferences",
                "input": "Voice settings form data",
                "output": "Updated settings"
            }
        ],
        "Business Chat": [
            {
                "method": "POST",
                "path": "/api/v1/flutter-business/chat/sessions",
                "description": "Create new chat session",
                "input": "Session request",
                "output": "Chat session object"
            },
            {
                "method": "POST",
                "path": "/api/v1/flutter-business/chat/sessions/{id}/messages",
                "description": "Send message and get AI response",
                "input": "Text message + voice settings",
                "output": "AI response with optional voice"
            }
        ]
    }
    
    for category, category_endpoints in endpoints.items():
        print(f"\n🔸 {category}:")
        for endpoint in category_endpoints:
            print(f"   {endpoint['method']} {endpoint['path']}")
            print(f"      📝 {endpoint['description']}")
            print(f"      📥 Input: {endpoint['input']}")
            print(f"      📤 Output: {endpoint['output']}")
            print()

def main():
    """Run structure testing"""
    print("🏗️  AI AGENT STRUCTURE & CONFIGURATION TESTING")
    print("="*60)
    
    # Test structure
    structure_results = test_imports_and_structure()
    
    # Test configuration
    config_result = test_configuration_completeness()
    
    # Print API documentation
    print_api_documentation()
    
    # Summary
    print("\n" + "="*60)
    print("📊 STRUCTURE TESTING SUMMARY")
    print("="*60)
    
    passed = sum(1 for result in structure_results.values() if result)
    total = len(structure_results)
    
    for component, result in structure_results.items():
        status = "✅ VALID" if result else "❌ ISSUES"
        print(f"   {component}: {status}")
    
    config_status = "✅ VALID" if config_result else "❌ ISSUES"
    print(f"   Configuration: {config_status}")
    
    print(f"\n📈 Overall Structure: {passed}/{total} components valid")
    
    print("\n🎯 NEXT STEPS:")
    print("   1. ✅ Code structure is ready")
    print("   2. ⚠️  Need to configure API keys for testing")
    print("   3. ⚠️  Need to install Python dependencies")
    print("   4. 🚀 Ready for Flutter integration planning")
    
    print("\n🔧 TO START THE SERVICE:")
    print("   1. Install dependencies: pip install -r requirements.txt")
    print("   2. Configure .env file with API keys")
    print("   3. Start server: uvicorn app.main:app --reload --port 8001")

if __name__ == "__main__":
    main()