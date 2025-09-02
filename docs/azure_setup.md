# Azure Setup Guide

This guide will help you set up the required Azure resources for the Law Firm Chatbot.

## Prerequisites

- Azure subscription
- Azure CLI installed and configured
- PowerShell or Bash terminal

## Required Azure Services

1. **Azure Storage Account** (for document storage)
2. **Azure OpenAI Service** (for embeddings)
3. **Azure Cognitive Search** (for vector search)
4. **Azure AD B2C** (for user authentication) – see `docs/azure_b2c.md` for detailed provisioning steps.

## Step-by-Step Setup

### 1. Create Resource Group

```bash
# Create a resource group
az group create --name law-firm-chatbot-rg --location eastus
```

### 2. Create Azure Storage Account

```bash
# Create storage account
az storage account create \
  --name lawfirmchatbotstorage \
  --resource-group law-firm-chatbot-rg \
  --location eastus \
  --sku Standard_LRS \
  --kind StorageV2

# Get storage account key
az storage account keys list \
  --account-name lawfirmchatbotstorage \
  --resource-group law-firm-chatbot-rg \
  --query '[0].value' \
  --output tsv
```

### 3. Create Azure OpenAI Service

```bash
# Create OpenAI service
az cognitiveservices account create \
  --name law-firm-chatbot-openai \
  --resource-group law-firm-chatbot-rg \
  --location eastus \
  --kind OpenAI \
  --sku S0

# Get OpenAI endpoint and key
az cognitiveservices account show \
  --name law-firm-chatbot-openai \
  --resource-group law-firm-chatbot-rg \
  --query 'properties.endpoint' \
  --output tsv

az cognitiveservices account keys list \
  --name law-firm-chatbot-openai \
  --resource-group law-firm-chatbot-rg \
  --query 'key1' \
  --output tsv
```

### 4. Deploy Embedding Model

```bash
# Deploy text-embedding-ada-002 model
az cognitiveservices account deployment create \
  --name law-firm-chatbot-openai \
  --resource-group law-firm-chatbot-rg \
  --deployment-name text-embedding-ada-002 \
  --model-name text-embedding-ada-002 \
  --model-version "2" \
  --model-format OpenAI \
  --scale-settings-scale-type "Standard"
```

### 5. Create Azure Cognitive Search

```bash
# Create search service
az search service create \
  --name law-firm-chatbot-search \
  --resource-group law-firm-chatbot-rg \
  --location eastus \
  --sku Standard

# Get search service key
az search admin-key show \
  --service-name law-firm-chatbot-search \
  --resource-group law-firm-chatbot-rg \
  --query 'primaryKey' \
  --output tsv
```

## Environment Variables

After creating the Azure resources, update your `.env` file with the following values:

```env
# Azure Storage
AZURE_STORAGE_ACCOUNT_NAME=lawfirmchatbotstorage
AZURE_STORAGE_ACCOUNT_KEY=<storage_account_key>
AZURE_BLOB_CONTAINER_NAME=documents

# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://law-firm-chatbot-openai.openai.azure.com/
AZURE_OPENAI_API_KEY=<openai_api_key>
AZURE_OPENAI_API_VERSION=2024-02-01
AZURE_OPENAI_EMBEDDING_MODEL=text-embedding-ada-002

# Azure Cognitive Search
AZURE_SEARCH_ENDPOINT=https://law-firm-chatbot-search.search.windows.net
AZURE_SEARCH_ADMIN_KEY=<search_admin_key>
AZURE_SEARCH_INDEX_NAME=documents-index

# API Configuration
API_KEY=your_secure_api_key_here
SECRET_KEY=your_secret_key_for_jwt_signing
```

## Resource Cleanup

To delete all resources when no longer needed:

```bash
az group delete --name law-firm-chatbot-rg --yes --no-wait
```

## Cost Optimization Tips

1. **Storage**: Use Standard_LRS for cost-effective storage
2. **OpenAI**: Monitor token usage and set quotas
3. **Search**: Use Basic tier for development, Standard for production
4. **Auto-shutdown**: Consider implementing auto-shutdown for development environments

## Security Considerations

1. **Network Access**: Configure firewall rules for production
2. **Private Endpoints**: Use private endpoints for secure connectivity
3. **Managed Identity**: Use managed identities instead of keys where possible
4. **Key Rotation**: Implement regular key rotation policies

## Troubleshooting

### Common Issues

1. **Storage Access Denied**
   - Verify storage account key
   - Check container permissions
   - Ensure container exists

2. **OpenAI API Errors**
   - Verify endpoint URL format
   - Check API key validity
   - Ensure model deployment is complete

3. **Search Service Errors**
   - Verify search service is running
   - Check admin key permissions
   - Ensure correct endpoint format

### Monitoring

Enable monitoring for all services:

```bash
# Enable diagnostic settings
az monitor diagnostic-settings create \
  --name chatbot-diagnostics \
  --resource law-firm-chatbot-openai \
  --resource-group law-firm-chatbot-rg \
  --resource-type Microsoft.CognitiveServices/accounts \
  --logs '[{"category":"Audit","enabled":true}]'
```
