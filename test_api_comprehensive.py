"""
Comprehensive test for the Law Firm Chatbot API
"""

import requests
import json

# API configuration
BASE_URL = "http://localhost:8000"
API_KEY = "law-firm-api-key-2024"  # From .env file

def test_endpoint(method, endpoint, headers=None, data=None, description=""):
    """Test an API endpoint and return the result."""
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method.upper() == "GET":
            response = requests.get(url, headers=headers)
        elif method.upper() == "POST":
            response = requests.post(url, headers=headers, json=data)
        else:
            return f"❌ Unsupported method: {method}"
        
        status = "✅" if response.status_code < 400 else "❌"
        return f"{status} {description}: {response.status_code} - {endpoint}"
        
    except Exception as e:
        return f"❌ {description}: Connection Error - {str(e)}"

def main():
    """Run comprehensive API tests."""
    print("=== Law Firm Chatbot API Tests ===\n")
    
    # Test public endpoints (no API key required)
    print("📋 Public Endpoints:")
    print(test_endpoint("GET", "/", description="Root endpoint"))
    print(test_endpoint("GET", "/api/v1/health", description="Health check"))
    print(test_endpoint("GET", "/docs", description="API documentation"))
    print()
    
    # Test protected endpoints (API key required)
    headers_with_api_key = {"X-API-Key": API_KEY}
    
    print("🔒 Protected Endpoints:")
    print(test_endpoint("GET", "/api/v1/health/detailed", headers=headers_with_api_key, description="Detailed health check"))
    print(test_endpoint("GET", "/api/v1/documents", headers=headers_with_api_key, description="List documents"))
    print(test_endpoint("GET", "/api/v1/search", headers=headers_with_api_key, description="Search documents"))
    print()
    
    # Test with invalid API key
    invalid_headers = {"X-API-Key": "invalid-key"}
    print("🚫 Invalid API Key Tests:")
    print(test_endpoint("GET", "/api/v1/health/detailed", headers=invalid_headers, description="Should fail with invalid key"))
    print()
    
    # Test Azure OpenAI integration
    print("🤖 Azure OpenAI Tests:")
    search_data = {
        "query": "test legal document",
        "top_k": 5
    }
    print(test_endpoint("POST", "/api/v1/search", headers=headers_with_api_key, data=search_data, description="Search with embedding"))
    print()
    
    print("=== Test Complete ===")

if __name__ == "__main__":
    main()
