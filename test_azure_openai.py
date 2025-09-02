"""
Test script to check Azure OpenAI configuration.
"""

import os
from app.core.config import settings
from app.services.azure_openai import AzureOpenAIService

def test_azure_openai_config():
    """Test Azure OpenAI configuration."""
    print("=== Azure OpenAI Configuration Test ===\n")
    
    # Check environment variables
    print("Environment Variables:")
    print(f"AZURE_OPENAI_ENDPOINT: {'✅ Set' if os.getenv('AZURE_OPENAI_ENDPOINT') else '❌ Not set'}")
    print(f"AZURE_OPENAI_API_KEY: {'✅ Set' if os.getenv('AZURE_OPENAI_API_KEY') else '❌ Not set'}")
    print(f"AZURE_OPENAI_API_VERSION: {os.getenv('AZURE_OPENAI_API_VERSION', 'Not set')}")
    print(f"AZURE_OPENAI_EMBEDDING_DEPLOYMENT: {os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT', 'Not set')}")
    print(f"AZURE_OPENAI_CHAT_DEPLOYMENT: {os.getenv('AZURE_OPENAI_CHAT_DEPLOYMENT', 'Not set')}")
    print()
    
    # Check settings values
    print("Settings Values:")
    try:
        print(f"azure_openai_endpoint: {settings.azure_openai_endpoint}")
        print(f"azure_openai_api_version: {settings.azure_openai_api_version}")
        print(f"azure_openai_embedding_model: {settings.azure_openai_embedding_model}")
        print(f"azure_openai_embedding_deployment: {settings.azure_openai_embedding_deployment}")
        print(f"azure_openai_chat_deployment: {settings.azure_openai_chat_deployment}")
    except Exception as e:
        print(f"❌ Error reading settings: {e}")
        return
    print()
    
    # Test service initialization
    print("Service Test:")
    try:
        service = AzureOpenAIService()
        print("✅ Azure OpenAI service initialized successfully")
        
        # Test getting embedding dimensions
        try:
            dimensions = service.get_embedding_dimensions()
            print(f"✅ Embedding dimensions: {dimensions}")
        except Exception as e:
            print(f"❌ Error getting embedding dimensions: {e}")
            
    except Exception as e:
        print(f"❌ Error initializing Azure OpenAI service: {e}")

if __name__ == "__main__":
    test_azure_openai_config()
