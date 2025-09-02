#!/usr/bin/env python3
"""
Direct test of Azure OpenAI GPT-4.1-mini deployment
"""

import asyncio
import os
from openai import AsyncAzureOpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_gpt41_mini_deployment():
    """Test GPT-4.1-mini deployment directly."""
    
    print("🔍 Testing GPT-4.1-mini Azure OpenAI Deployment")
    print("=" * 50)
    
    # Get configuration from environment
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01")
    deployment = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4.1-mini")
    
    print(f"Endpoint: {endpoint}")
    print(f"API Version: {api_version}")
    print(f"Deployment: {deployment}")
    print()
    
    try:
        # Initialize client
        client = AsyncAzureOpenAI(
            api_key=api_key,
            api_version=api_version,
            azure_endpoint=endpoint
        )
        
        # Test simple completion
        print("Sending test message...")
        response = await client.chat.completions.create(
            model=deployment,
            messages=[
                {"role": "system", "content": "You are a helpful legal assistant."},
                {"role": "user", "content": "Hello, can you help me with a simple legal question?"}
            ],
            max_tokens=150,
            temperature=0.7
        )
        
        print("✅ SUCCESS: GPT-4.1-mini is working!")
        print(f"Response: {response.choices[0].message.content}")
        print(f"Model: {response.model}")
        print(f"Usage: {response.usage}")
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        
        # Check if it's a deployment not found error
        if "DeploymentNotFound" in str(e):
            print("   → The 'gpt-4.1-mini' deployment was not found.")
            print("   → Check your Azure OpenAI resource for available deployments.")
        elif "401" in str(e):
            print("   → Authentication failed. Check your API key.")
        elif "403" in str(e):
            print("   → Access forbidden. Check your permissions.")
        elif "404" in str(e):
            print("   → Endpoint not found. Check your Azure OpenAI endpoint URL.")
        
        return False

async def list_available_deployments():
    """Try to list available deployments (if possible)."""
    print("\n🔍 Checking deployment information...")
    
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    
    # Check common deployment names
    common_deployments = [
        "gpt-4",
        "gpt-4-turbo", 
        "gpt-4o-mini",
        "gpt-4.1-mini",
        "gpt-35-turbo",
        "gpt-4o"
    ]
    
    print("Testing common deployment names:")
    for deployment in common_deployments:
        try:
            client = AsyncAzureOpenAI(
                api_key=api_key,
                api_version="2024-02-01",
                azure_endpoint=endpoint
            )
            
            # Quick test
            response = await client.chat.completions.create(
                model=deployment,
                messages=[{"role": "user", "content": "test"}],
                max_tokens=1
            )
            print(f"  ✅ {deployment} - Available")
        except Exception as e:
            if "DeploymentNotFound" in str(e):
                print(f"  ❌ {deployment} - Not found")
            else:
                print(f"  ⚠️  {deployment} - Error: {str(e)[:50]}...")

if __name__ == "__main__":
    asyncio.run(test_gpt41_mini_deployment())
    asyncio.run(list_available_deployments())
