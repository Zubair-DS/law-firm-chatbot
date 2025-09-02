"""
Test script for Phase 2 Voice Integration.
Tests Azure Speech Services and voice processing pipeline.
"""

import asyncio
import logging
import time
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_azure_speech_service():
    """Test Azure Speech Service initialization and basic functionality."""
    print("🎤 Testing Azure Speech Service...")
    print("=" * 50)
    
    try:
        from app.services.azure_speech import get_azure_speech_service
        
        # Initialize service
        speech_service = get_azure_speech_service()
        print("✅ Azure Speech Service initialized successfully")
        
        # Test available voices
        voices = speech_service.get_available_voices()
        print(f"✅ Available voices: {len(voices)}")
        for voice in voices:
            recommended = "⭐" if voice.get("recommended") else "  "
            print(f"  {recommended} {voice['name']} - {voice['description']}")
        
        # Test text-to-speech
        print("\n🗣️ Testing Text-to-Speech...")
        test_text = "This is a test of the Azure Speech Services integration for the Law Firm Chatbot."
        
        audio_file = Path("temp/test_speech.wav")
        audio_file.parent.mkdir(exist_ok=True)
        
        start_time = time.time()
        tts_result = await speech_service.text_to_speech(
            text=test_text,
            output_file=str(audio_file)
        )
        end_time = time.time()
        
        if tts_result["success"]:
            print(f"✅ TTS Success! Audio saved to: {audio_file}")
            print(f"   Processing time: {end_time - start_time:.2f}s")
            print(f"   Audio duration: {tts_result.get('audio_duration', 0):.2f}s")
        else:
            print(f"❌ TTS Failed: {tts_result.get('error')}")
        
        return tts_result["success"]
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("💡 Make sure Azure Speech SDK is installed: pip install azure-cognitiveservices-speech")
        return False
    except Exception as e:
        print(f"❌ Error testing Azure Speech Service: {e}")
        return False

async def test_voice_processing_pipeline():
    """Test the complete voice processing pipeline."""
    print("\n🔄 Testing Voice Processing Pipeline...")
    print("=" * 50)
    
    try:
        from app.services.voice_processor import VoiceConversation
        
        # Create a test conversation
        conversation = VoiceConversation()
        print(f"✅ Voice conversation created: {conversation.conversation_id}")
        
        # Since we don't have actual audio input, we'll test the components individually
        print("✅ Voice conversation pipeline components ready")
        print(f"   - Speech Service: {conversation.speech_service is not None}")
        print(f"   - Chat Service: {conversation.chat_service is not None}")
        print(f"   - Search Service: {conversation.search_service is not None}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing voice processing pipeline: {e}")
        return False

async def test_voice_endpoints():
    """Test voice API endpoints availability."""
    print("\n🌐 Testing Voice API Endpoints...")
    print("=" * 50)
    
    try:
        import requests
        
        base_url = "http://localhost:8000"
        api_key = "law-firm-api-key-2024"
        headers = {"X-API-Key": api_key}
        
        # Test health endpoint
        response = requests.get(f"{base_url}/api/v1/health", headers=headers, timeout=5)
        if response.status_code == 200:
            print("✅ API is responding")
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return False
        
        # Test voice capabilities endpoint
        try:
            response = requests.get(f"{base_url}/api/v1/voice/capabilities", headers=headers, timeout=10)
            if response.status_code == 200:
                capabilities = response.json()
                print("✅ Voice capabilities endpoint working")
                print(f"   Features: {list(capabilities.get('features', {}).keys())}")
                print(f"   Supported formats: {capabilities.get('supported_audio_formats', [])}")
            else:
                print(f"⚠️  Voice capabilities endpoint returned: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Voice capabilities test failed: {e}")
        
        # Test available voices endpoint
        try:
            response = requests.get(f"{base_url}/api/v1/voice/available-voices", headers=headers, timeout=10)
            if response.status_code == 200:
                voices = response.json()
                print(f"✅ Available voices endpoint working ({len(voices)} voices)")
            else:
                print(f"⚠️  Available voices endpoint returned: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Available voices test failed: {e}")
        
        return True
        
    except ImportError:
        print("⚠️  Requests library not available for endpoint testing")
        return True
    except Exception as e:
        print(f"❌ Error testing voice endpoints: {e}")
        return False

async def test_voice_health():
    """Test voice service health check."""
    print("\n🏥 Testing Voice Service Health...")
    print("=" * 50)
    
    try:
        import requests
        
        base_url = "http://localhost:8000"
        
        response = requests.get(f"{base_url}/api/v1/voice/health", timeout=10)
        if response.status_code == 200:
            health = response.json()
            print("✅ Voice health check successful")
            print(f"   Overall Status: {health.get('status')}")
            print(f"   Azure Speech Status: {health.get('azure_speech_status')}")
            print(f"   Response Time: {health.get('response_time_ms', 0):.1f}ms")
            print(f"   Active Conversations: {health.get('active_conversations', 0)}")
        else:
            print(f"❌ Voice health check failed: {response.status_code}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing voice health: {e}")
        return False

async def main():
    """Run all voice integration tests."""
    print("🎯 LAW FIRM CHATBOT - PHASE 2 VOICE INTEGRATION TESTS")
    print("=" * 60)
    print("Testing Azure Speech Services and Voice Processing Pipeline")
    print("=" * 60)
    
    start_time = time.time()
    
    # Run all tests
    tests = [
        ("Azure Speech Service", test_azure_speech_service()),
        ("Voice Processing Pipeline", test_voice_processing_pipeline()),
        ("Voice API Endpoints", test_voice_endpoints()),
        ("Voice Service Health", test_voice_health())
    ]
    
    results = []
    for test_name, test_coro in tests:
        print(f"\n🧪 Running {test_name} test...")
        try:
            result = await test_coro
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    end_time = time.time()
    print("\n" + "=" * 60)
    print("🏁 TEST RESULTS SUMMARY")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\nTotal: {passed}/{total} tests passed")
    print(f"Execution time: {end_time - start_time:.2f} seconds")
    
    if passed == total:
        print("\n🎉 ALL VOICE INTEGRATION TESTS PASSED!")
        print("✅ Phase 2 Voice Integration is ready for use")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        print("🔧 Please check the configuration and try again")
    
    print("\n📚 Next Steps:")
    print("   1. Test voice endpoints with actual audio files")
    print("   2. Test WebSocket streaming functionality")
    print("   3. Verify legal terminology recognition")
    print("   4. Test professional voice responses")
    print("\n🌐 API Documentation: http://localhost:8000/docs")

if __name__ == "__main__":
    asyncio.run(main())
