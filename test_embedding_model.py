"""
Quick test for text-embedding-3-small deployment.
"""

import os
from openai import AzureOpenAI

def test_new_embedding_model():
    endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
    api_key = os.getenv('AZURE_OPENAI_API_KEY')
    
    print("Testing text-embedding-3-small deployment...")
    
    try:
        client = AzureOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            api_version="2024-02-01"
        )
        
        response = client.embeddings.create(
            model="text-embedding-3-small",
            input="This is a test document for legal chatbot."
        )
        
        embedding = response.data[0].embedding
        print(f"✅ Success! Embedding dimensions: {len(embedding)}")
        print(f"First 5 values: {embedding[:5]}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_new_embedding_model()
