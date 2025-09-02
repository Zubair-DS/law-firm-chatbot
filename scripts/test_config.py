"""
Simple configuration test for Law Firm Chatbot
Tests basic configuration loading without async operations
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def test_configuration():
    """Test basic configuration loading"""
    print("🧪 Testing Law Firm Chatbot Configuration")
    print("=" * 50)
    
    try:
        from app.core.config import get_settings
        settings = get_settings()
        
        print("✅ Configuration loaded successfully!")
        print(f"   - App Name: {settings.app_name}")
        print(f"   - Environment: {settings.environment}")
        print(f"   - Resource Group: {settings.azure_resource_group}")
        print(f"   - Storage Account: {settings.azure_storage_account_name}")
        print(f"   - Search Service: {settings.azure_search_service_name}")
        print(f"   - OpenAI Endpoint: {settings.azure_openai_endpoint}")
        print(f"   - Chat Model: {settings.azure_openai_chat_deployment}")
        print(f"   - Embedding Model: {settings.azure_openai_embedding_deployment}")
        print()
        
        # Test file types configuration
        print("📁 File Configuration:")
        print(f"   - Supported Types: {settings.supported_file_types}")
        print(f"   - Max File Size: {settings.max_file_size_mb}MB")
        print()
        
        # Test chat configuration
        print("💬 Chat Configuration:")
        print(f"   - Max Tokens: {settings.chat_max_tokens}")
        print(f"   - Temperature: {settings.chat_temperature}")
        print(f"   - Max Response Tokens: {settings.chat_max_response_tokens}")
        print()
        
        print("🎉 All configuration tests passed!")
        print()
        print("Next steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Start the application: uvicorn app.main:app --reload")
        print("3. Open http://localhost:8000/docs for API documentation")
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_configuration()
