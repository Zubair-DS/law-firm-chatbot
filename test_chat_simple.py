#!/usr/bin/env python3
"""
Simple test to verify GPT-4.1-mini is working via the chat endpoint.
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"
API_KEY = "law-firm-api-key-2024"

def test_chat():
    print("🧪 Testing GPT-4.1-mini Chat Endpoint")
    print("=" * 50)
    
    # First verify API is responding
    try:
        health_response = requests.get(f"{BASE_URL}/api/v1/health", timeout=5)
        if health_response.status_code != 200:
            print(f"❌ API health check failed: {health_response.status_code}")
            return False
        print("✅ API is responding")
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        return False
    
    # Test chat endpoint
    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    }
    
    data = {
        "message": "Hello! Can you help me with a simple legal question?",
        "conversation_id": "test-gpt41-mini"
    }
    
    print(f"🔄 Sending request to: {BASE_URL}/api/v1/chat")
    print(f"📝 Message: {data['message']}")
    print("⏳ Please wait...")
    
    start_time = time.time()
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/chat",
            headers=headers,
            json=data,
            timeout=60  # Increased timeout for chat responses
        )
        
        elapsed_time = time.time() - start_time
        
        print(f"⏱️  Response time: {elapsed_time:.2f}s")
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ SUCCESS: GPT-4.1-mini is working!")
            print("\n📝 Response:")
            print("-" * 40)
            print(json.dumps(result, indent=2))
            print("-" * 40)
            return True
        else:
            print(f"❌ FAILED: HTTP {response.status_code}")
            print(f"🔍 Response: {response.text}")
            
            # Try to parse error details
            try:
                error_data = response.json()
                if 'detail' in error_data:
                    print(f"💬 Error detail: {error_data['detail']}")
            except:
                pass
            
            return False
            
    except requests.exceptions.Timeout:
        print("❌ TIMEOUT: Request took longer than 60 seconds")
        return False
    except requests.exceptions.ConnectionError:
        print("❌ CONNECTION ERROR: Could not connect to the server")
        return False
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR: {e}")
        return False

if __name__ == "__main__":
    success = test_chat()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 GPT-4.1-mini is working correctly!")
        print("📍 Configuration: gpt-4.1-mini with API version 2024-12-01-preview")
    else:
        print("⚠️  GPT-4.1-mini test failed")
        print("💡 Check the server logs for more details")
        print("🔧 Verify Azure OpenAI deployment configuration")
    
    print(f"🌐 API Documentation: {BASE_URL}/docs")
