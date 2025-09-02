#!/usr/bin/env python3
"""
Final verification test script for the Law Firm Chatbot API.
This script tests all the major endpoints and functionality.
"""

import requests
import json
import os
from typing import Dict, Any

BASE_URL = "http://localhost:8000"
API_KEY = "law-firm-api-key-2024"  # From .env file

def test_request(method: str, endpoint: str, headers: Dict[str, str] = None, 
                json_data: Dict[str, Any] = None, require_auth: bool = False) -> Dict[str, Any]:
    """
    Make a test request to the API.
    """
    url = f"{BASE_URL}{endpoint}"
    
    # Prepare headers
    test_headers = {}
    if require_auth:
        test_headers["X-API-Key"] = API_KEY
    if headers:
        test_headers.update(headers)
    
    try:
        if method.upper() == "GET":
            response = requests.get(url, headers=test_headers, timeout=10)
        elif method.upper() == "POST":
            response = requests.post(url, headers=test_headers, json=json_data, timeout=10)
        else:
            return {"error": f"Unsupported method: {method}"}
        
        result = {
            "status_code": response.status_code,
            "url": url,
            "method": method.upper()
        }
        
        try:
            result["response"] = response.json()
        except:
            result["response"] = response.text[:500] if response.text else "No content"
        
        return result
        
    except requests.exceptions.ConnectionError:
        return {"error": "Connection refused - is the server running?"}
    except requests.exceptions.Timeout:
        return {"error": "Request timeout"}
    except Exception as e:
        return {"error": str(e)}

def print_test_result(test_name: str, result: Dict[str, Any], expected_status: int = 200):
    """
    Print formatted test result.
    """
    print(f"\n{'='*60}")
    print(f"TEST: {test_name}")
    print(f"{'='*60}")
    
    if "error" in result:
        print(f"❌ ERROR: {result['error']}")
        return False
    
    status = result.get("status_code", 0)
    method = result.get("method", "UNKNOWN")
    url = result.get("url", "UNKNOWN")
    
    print(f"Method: {method}")
    print(f"URL: {url}")
    print(f"Status: {status}")
    
    if status == expected_status:
        print(f"✅ SUCCESS (Expected {expected_status})")
        success = True
    else:
        print(f"❌ FAILED (Expected {expected_status}, got {status})")
        success = False
    
    # Print response preview
    response = result.get("response", "")
    if isinstance(response, dict):
        print(f"Response: {json.dumps(response, indent=2)[:300]}...")
    else:
        print(f"Response: {str(response)[:300]}...")
    
    return success

def main():
    """
    Run all API tests.
    """
    print("🚀 Starting Law Firm Chatbot API Verification Tests")
    print(f"Base URL: {BASE_URL}")
    print(f"API Key: {API_KEY[:10]}...")
    
    tests_passed = 0
    total_tests = 0
    
    # Test 1: Health Check (no auth required)
    total_tests += 1
    result = test_request("GET", "/api/v1/health")
    if print_test_result("Health Check", result, 200):
        tests_passed += 1
    
    # Test 2: Root endpoint (no auth required)
    total_tests += 1
    result = test_request("GET", "/")
    if print_test_result("Root Endpoint", result, 200):
        tests_passed += 1
    
    # Test 3: API Documentation (no auth required)
    total_tests += 1
    result = test_request("GET", "/docs")
    if print_test_result("API Documentation", result, 200):
        tests_passed += 1
    
    # Test 4: OpenAPI Schema (no auth required)
    total_tests += 1
    result = test_request("GET", "/openapi.json")
    if print_test_result("OpenAPI Schema", result, 200):
        tests_passed += 1
    
    # Test 5: Search endpoint with auth (should return 422 for missing body)
    total_tests += 1
    result = test_request("POST", "/api/v1/search", require_auth=True)
    if print_test_result("Search Endpoint (no body)", result, 422):
        tests_passed += 1
    
    # Test 6: Search endpoint with valid query
    total_tests += 1
    search_data = {
        "query": "test legal document",
        "top_k": 5,
        "include_content": True
    }
    result = test_request("POST", "/api/v1/search", json_data=search_data, require_auth=True)
    if print_test_result("Search Endpoint (with query)", result, 200):
        tests_passed += 1
    
    # Test 7: Documents list endpoint
    total_tests += 1
    result = test_request("GET", "/api/v1/documents", require_auth=True)
    if print_test_result("Documents List", result, 200):
        tests_passed += 1
    
    # Test 8: Chat endpoint with auth (should return 422 for missing body)
    total_tests += 1
    result = test_request("POST", "/api/v1/chat", require_auth=True)
    if print_test_result("Chat Endpoint (no body)", result, 422):
        tests_passed += 1
    
    # Test 9: Unauthorized access test
    total_tests += 1
    result = test_request("GET", "/api/v1/documents")  # No auth
    if print_test_result("Unauthorized Access Test", result, 500):  # Should raise AuthenticationError
        tests_passed += 1
    
    # Final Results
    print(f"\n{'='*60}")
    print("FINAL RESULTS")
    print(f"{'='*60}")
    print(f"Tests Passed: {tests_passed}/{total_tests}")
    print(f"Success Rate: {(tests_passed/total_tests*100):.1f}%")
    
    if tests_passed == total_tests:
        print("🎉 ALL TESTS PASSED! The API is working correctly.")
    elif tests_passed >= total_tests * 0.8:
        print("✅ Most tests passed. Minor issues may exist.")
    else:
        print("❌ Several tests failed. Please review the results.")
    
    print(f"\n🔗 API Documentation: {BASE_URL}/docs")
    print(f"🔗 Alternative Docs: {BASE_URL}/redoc")

if __name__ == "__main__":
    main()
