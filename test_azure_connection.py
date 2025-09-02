"""
Test Azure OpenAI connection and check available deployments.
"""

import os
from openai import AzureOpenAI

def test_azure_openai_connection():
    """Test connection to Azure OpenAI and list deployments."""
    
    endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
    api_key = os.getenv('AZURE_OPENAI_API_KEY')
    api_version = os.getenv('AZURE_OPENAI_API_VERSION', '2024-02-01')
    
    print("=== Azure OpenAI Connection Test ===")
    print(f"Endpoint: {endpoint}")
    print(f"API Version: {api_version}")
    print(f"API Key: {'Set' if api_key else 'Not set'}")
    print()
    
    if not endpoint or not api_key:
        print("❌ Missing required environment variables")
        return
    
    try:
        # Initialize client
        client = AzureOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            api_version=api_version
        )
        
        print("✅ Client initialized successfully")
        
        # Test with a simple embedding request
        print("Testing embedding generation...")
        
        # Try common deployment names
        deployment_names = [
            "text-embedding-ada-002",
            "text-embedding-3-small", 
            "text-embedding-3-large",
            "embedding-ada-002",
            "ada-002"
        ]
        
        for deployment_name in deployment_names:
            try:
                print(f"  Trying deployment: {deployment_name}")
                response = client.embeddings.create(
                    model=deployment_name,
                    input="test"
                )
                print(f"  ✅ Success with deployment: {deployment_name}")
                print(f"  Embedding dimensions: {len(response.data[0].embedding)}")
                break
            except Exception as e:
                print(f"  ❌ Failed with {deployment_name}: {str(e)}")
                continue
        else:
            print("❌ No working embedding deployment found")
            
    except Exception as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    test_azure_openai_connection()
