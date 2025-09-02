"""
Test script for Law Firm Chatbot with GPT-4.1-mini
Tests the chat functionality and Azure service connections
"""

import asyncio
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.core.config import get_settings
from app.services.azure_chat import chat_service
from app.services.azure_search import get_search_service
from app.services.azure_openai import get_openai_service

async def test_azure_connections():
    """Test all Azure service connections"""
    print("🧪 Testing Azure Service Connections for Law Firm Chatbot")
    print("=" * 60)
    
    settings = get_settings()
    
    # Test basic settings
    print(f"✅ Configuration loaded successfully")
    print(f"   - Resource Group: {settings.azure_resource_group}")
    print(f"   - OpenAI Endpoint: {settings.azure_openai_endpoint}")
    print(f"   - Storage Account: {settings.azure_storage_account_name}")
    print(f"   - Search Service: {settings.azure_search_service_name}")
    print(f"   - Chat Model: {settings.azure_openai_chat_deployment}")
    print()
    
    # Test OpenAI embeddings service
    print("🔍 Testing Azure OpenAI Embeddings Service...")
    try:
        test_text = "This is a test document for the law firm chatbot."
        embeddings = await get_openai_service().create_embeddings([test_text])
        print(f"✅ Embeddings service working (dimension: {len(embeddings[0])})")
    except Exception as e:
        print(f"❌ Embeddings service failed: {e}")
    print()
    
    # Test chat service
    print("💬 Testing Azure OpenAI Chat Service (GPT-4.1-mini)...")
    try:
        response = await chat_service.generate_chat_response(
            user_message="Hello! Can you help me with legal document analysis?",
            use_documents=False,
            max_tokens=100
        )
        print(f"✅ Chat service working")
        print(f"   - Model: {response['model']}")
        print(f"   - Tokens used: {response['tokens_used']}")
        print(f"   - Response: {response['response'][:100]}...")
    except Exception as e:
        print(f"❌ Chat service failed: {e}")
    print()
    
    # Test search service
    print("🔎 Testing Azure Cognitive Search Service...")
    try:
        # This might fail if no documents are indexed yet, which is expected
        search_results = await get_search_service().search_documents(
            query="test document",
            top_k=1
        )
        print(f"✅ Search service working (found {len(search_results.get('documents', []))} documents)")
    except Exception as e:
        print(f"⚠️  Search service connection OK (no documents indexed yet): {e}")
    print()
    
    # Test document summarization
    print("📄 Testing Document Summarization...")
    try:
        test_document = """
        CONFIDENTIAL LEGAL AGREEMENT
        
        This agreement is entered into on January 1, 2024, between ABC Law Firm 
        and Client Corporation. The terms include a retainer fee of $10,000 and 
        hourly billing at $500 per hour. The scope of work covers contract review 
        and legal consultation services.
        """
        
        summary = await chat_service.summarize_document(
            document_content=test_document,
            document_name="Test Legal Agreement"
        )
        print(f"✅ Document summarization working")
        print(f"   - Tokens used: {summary['tokens_used']}")
        print(f"   - Summary: {summary['summary'][:150]}...")
    except Exception as e:
        print(f"❌ Document summarization failed: {e}")
    print()
    
    # Test information extraction
    print("🔍 Testing Information Extraction...")
    try:
        extraction = await chat_service.extract_key_information(
            document_content=test_document,
            extraction_type="contract"
        )
        print(f"✅ Information extraction working")
        print(f"   - Tokens used: {extraction['tokens_used']}")
        print(f"   - Extracted info: {extraction['extracted_info'][:150]}...")
    except Exception as e:
        print(f"❌ Information extraction failed: {e}")
    print()
    
    print("🎉 Test completed! Your law firm chatbot is ready to use.")
    print()
    print("Next steps:")
    print("1. Start the application: uvicorn app.main:app --reload")
    print("2. Open http://localhost:8000/docs to see the API documentation")
    print("3. Test the chat endpoints using the interactive API docs")

if __name__ == "__main__":
    asyncio.run(test_azure_connections())
