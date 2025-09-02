#!/usr/bin/env python3
"""
Test script to check if GPT-4.1 mini deployment is working correctly.
"""

import requests
import json

BASE_URL = "http://localhost:8000"
API_KEY = "law-firm-api-key-2024"

def test_chat_endpoint():
    """Test the chat endpoint to verify GPT-4.1 mini is working."""
    
    url = f"{BASE_URL}/api/v1/chat"
    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    }
    
    # Test with a simple chat message
    test_data = {
        "message": "Hello, can you help me with a legal question?",
        "conversation_id": "test-conversation-001"
    }
    
    print("🔍 Testing GPT-4.1 Mini Chat Deployment")
    print("=" * 50)
    print(f"URL: {url}")
    print(f"Test Message: {test_data['message']}")
    print()
    
    try:
        response = requests.post(url, headers=headers, json=test_data, timeout=30)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print()
        
        if response.status_code == 200:
            result = response.json()
            print("✅ SUCCESS: GPT-4.1 Mini is working!")
            print(f"Response: {json.dumps(result, indent=2)}")
            return True
        else:
            print(f"❌ FAILED: Status {response.status_code}")
            print(f"Error Response: {response.text}")
            
            # Try to parse as JSON if possible
            try:
                error_json = response.json()
                print(f"Error Details: {json.dumps(error_json, indent=2)}")
            except:
                pass
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ CONNECTION ERROR: Server not running on localhost:8000")
        return False
    except requests.exceptions.Timeout:
        print("❌ TIMEOUT ERROR: Request took longer than 30 seconds")
        return False
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR: {str(e)}")
        return False

def test_health_first():
    """First verify the API is responding."""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health", timeout=5)
        if response.status_code == 200:
            print("✅ API is responding")
            return True
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot reach API: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Testing GPT-4.1 Mini Deployment")
    print()
    
    # First check if API is responding
    if not test_health_first():
        print("Please ensure the FastAPI server is running with: python -m app.main")
        exit(1)
    
    print()
    
    # Test the chat endpoint
    success = test_chat_endpoint()
    
    print()
    print("=" * 50)
    if success:
        print("🎉 GPT-4.1 Mini deployment is working correctly!")
    else:
        print("⚠️  GPT-4.1 Mini deployment needs attention.")
        print("   Check Azure OpenAI deployment configuration.")
