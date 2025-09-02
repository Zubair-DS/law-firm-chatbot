"""
Azure resource setup script.
"""

import asyncio
import os
import sys
from azure.storage.blob import BlobServiceClient
from azure.search.documents.indexes import SearchIndexClient
from azure.core.credentials import AzureKeyCredential
import openai


async def setup_azure_resources():
    """Set up required Azure resources."""
    
    print("🚀 Setting up Azure resources for Law Firm Chatbot...")
    
    # Check environment variables
    required_vars = [
        "AZURE_STORAGE_ACCOUNT_NAME",
        "AZURE_STORAGE_ACCOUNT_KEY",
        "AZURE_BLOB_CONTAINER_NAME",
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_API_KEY",
        "AZURE_SEARCH_ENDPOINT",
        "AZURE_SEARCH_ADMIN_KEY",
        "AZURE_SEARCH_INDEX_NAME"
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please set these variables in your .env file")
        return False
    
    try:
        # 1. Setup Azure Blob Storage
        print("\n📦 Setting up Azure Blob Storage...")
        connection_string = (
            f"DefaultEndpointsProtocol=https;"
            f"AccountName={os.getenv('AZURE_STORAGE_ACCOUNT_NAME')};"
            f"AccountKey={os.getenv('AZURE_STORAGE_ACCOUNT_KEY')};"
            f"EndpointSuffix=core.windows.net"
        )
        
        blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        container_name = os.getenv('AZURE_BLOB_CONTAINER_NAME')
        
        try:
            container_client = blob_service_client.get_container_client(container_name)
            container_client.get_container_properties()
            print(f"✅ Container '{container_name}' already exists")
        except Exception:
            container_client = blob_service_client.create_container(container_name)
            print(f"✅ Created container '{container_name}'")
        
        # 2. Test Azure OpenAI
        print("\n🤖 Testing Azure OpenAI connection...")
        openai.api_type = "azure"
        openai.api_base = os.getenv('AZURE_OPENAI_ENDPOINT')
        openai.api_key = os.getenv('AZURE_OPENAI_API_KEY')
        openai.api_version = "2024-02-01"
        
        # Test with a simple embedding request
        try:
            response = openai.Embedding.create(
                engine="text-embedding-ada-002",
                input="test"
            )
            print("✅ Azure OpenAI connection successful")
        except Exception as e:
            print(f"❌ Azure OpenAI test failed: {str(e)}")
            return False
        
        # 3. Setup Azure Cognitive Search
        print("\n🔍 Setting up Azure Cognitive Search...")
        search_endpoint = os.getenv('AZURE_SEARCH_ENDPOINT')
        search_key = os.getenv('AZURE_SEARCH_ADMIN_KEY')
        index_name = os.getenv('AZURE_SEARCH_INDEX_NAME')
        
        credential = AzureKeyCredential(search_key)
        index_client = SearchIndexClient(endpoint=search_endpoint, credential=credential)
        
        try:
            index = index_client.get_index(index_name)
            print(f"✅ Search index '{index_name}' already exists")
        except Exception:
            print(f"ℹ️ Search index '{index_name}' will be created when the application starts")
        
        print("\n🎉 Azure resource setup completed successfully!")
        print("\nNext steps:")
        print("1. Start the application: uvicorn app.main:app --reload")
        print("2. Visit http://localhost:8000/docs for API documentation")
        print("3. Test the health endpoint: http://localhost:8000/api/v1/health")
        
        return True
        
    except Exception as e:
        print(f"❌ Setup failed: {str(e)}")
        return False


def main():
    """Main function."""
    if asyncio.run(setup_azure_resources()):
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
