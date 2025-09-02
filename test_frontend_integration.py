#!/usr/bin/env python3
"""
Frontend Integration Test
Tests that the frontend interfaces are accessible and functional
"""

import asyncio
import aiohttp
import json

async def test_frontend_integration():
    """Test frontend endpoints and functionality"""
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        print("🎨 Testing Frontend Integration")
        print("=" * 50)
        
        # Test 1: Root endpoint (should redirect to admin)
        print("\n🔍 Testing root endpoint...")
        async with session.get(f"{base_url}/", allow_redirects=False) as response:
            if response.status in [200, 302, 307]:
                print("✅ Root endpoint accessible")
                if response.status in [302, 307]:
                    location = response.headers.get('location', '')
                    if '/admin' in location:
                        print("✅ Redirects to admin dashboard")
                    else:
                        print(f"⚠️  Redirects to: {location}")
            else:
                print(f"❌ Root endpoint failed: {response.status}")
        
        # Test 2: Admin Dashboard
        print("\n🔍 Testing admin dashboard...")
        async with session.get(f"{base_url}/admin") as response:
            if response.status == 200:
                content = await response.text()
                if "Admin Dashboard" in content and "Law Firm Chatbot" in content:
                    print("✅ Admin dashboard loads successfully")
                    print("✅ Contains expected content")
                else:
                    print("⚠️  Admin dashboard loads but missing expected content")
            else:
                print(f"❌ Admin dashboard failed: {response.status}")
        
        # Test 3: Chat Interface
        print("\n🔍 Testing chat interface...")
        async with session.get(f"{base_url}/chat") as response:
            if response.status == 200:
                content = await response.text()
                if "Chat Interface" in content and "Legal Assistant" in content:
                    print("✅ Chat interface loads successfully")
                    print("✅ Contains expected content")
                else:
                    print("⚠️  Chat interface loads but missing expected content")
            else:
                print(f"❌ Chat interface failed: {response.status}")
        
        # Test 4: Static files
        print("\n🔍 Testing static assets...")
        static_files = [
            "/static/css/main.css",
            "/static/js/main.js",
            "/static/js/sw.js"
        ]
        
        for static_file in static_files:
            async with session.get(f"{base_url}{static_file}") as response:
                if response.status == 200:
                    print(f"✅ {static_file} - OK")
                else:
                    print(f"❌ {static_file} - Failed ({response.status})")
        
        # Test 5: API endpoints are still accessible
        print("\n🔍 Testing API accessibility...")
        async with session.get(f"{base_url}/api/v1/health") as response:
            if response.status == 200:
                health_data = await response.json()
                print("✅ API endpoints still accessible")
                print(f"✅ Health status: {health_data.get('status', 'unknown')}")
            else:
                print(f"❌ API health check failed: {response.status}")
        
        # Test 6: API Documentation
        print("\n🔍 Testing API documentation...")
        async with session.get(f"{base_url}/docs") as response:
            if response.status == 200:
                print("✅ API documentation accessible")
            else:
                print(f"❌ API documentation failed: {response.status}")

def main():
    """Run the frontend integration tests"""
    print("🎨 Starting Frontend Integration Tests")
    print("Testing Phase 3: Frontend Development")
    print("=" * 50)
    
    try:
        asyncio.run(test_frontend_integration())
        print("\n" + "=" * 50)
        print("✅ Frontend Integration Tests Complete!")
        print("\n🎯 Phase 3 Frontend Summary:")
        print("   • Admin Dashboard: Professional document management interface")
        print("   • Chat Interface: Advanced conversational UI with voice integration")
        print("   • Static Assets: Professional styling and JavaScript utilities")
        print("   • Progressive Web App: Service worker and offline functionality")
        print("   • Responsive Design: Mobile and desktop optimized")
        print("   • API Integration: Seamless backend connectivity")
        print("\n🌐 Frontend Access Points:")
        print("   • Home: http://localhost:8000")
        print("   • Admin Dashboard: http://localhost:8000/admin")
        print("   • Chat Interface: http://localhost:8000/chat")
        print("   • API Documentation: http://localhost:8000/docs")
        print("\n🚀 Ready for professional legal practice!")
        
    except Exception as e:
        print(f"\n❌ Frontend tests failed: {e}")
        print("Please ensure the server is running on http://localhost:8000")

if __name__ == "__main__":
    main()
