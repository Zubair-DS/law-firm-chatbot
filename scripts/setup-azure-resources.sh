#!/bin/bash
# Azure Setup Script for Law Firm Chatbot
# This script creates the necessary Azure resources for the chatbot

echo "=== Setting up Azure resources for Law Firm Chatbot ==="

# Configuration
RESOURCE_GROUP="rg-integration-portal-mvp"
STORAGE_ACCOUNT_NAME=$(az storage account list --resource-group $RESOURCE_GROUP --query "[0].name" --output tsv)
SEARCH_SERVICE_NAME=$(az search service list --resource-group $RESOURCE_GROUP --query "[0].name" --output tsv)
CONTAINER_NAME="documents"
INDEX_NAME="law-firm-documents"

echo "Using Storage Account: $STORAGE_ACCOUNT_NAME"
echo "Using Search Service: $SEARCH_SERVICE_NAME"

# Get storage account key
echo "Getting storage account key..."
STORAGE_KEY=$(az storage account keys list --account-name $STORAGE_ACCOUNT_NAME --resource-group $RESOURCE_GROUP --query "[0].value" --output tsv)

# Create blob container for documents
echo "Creating blob container '$CONTAINER_NAME'..."
az storage container create \
    --name $CONTAINER_NAME \
    --account-name $STORAGE_ACCOUNT_NAME \
    --account-key $STORAGE_KEY \
    --public-access off

# Get search admin key
echo "Getting search admin key..."
SEARCH_KEY=$(az search admin-key show --service-name $SEARCH_SERVICE_NAME --resource-group $RESOURCE_GROUP --query "primaryKey" --output tsv)

# Create search index (this will be done via the Python application, but we can prepare the schema)
echo "Search index '$INDEX_NAME' will be created by the application on first run."

echo ""
echo "=== Azure Setup Complete ==="
echo "Storage Container: $CONTAINER_NAME"
echo "Search Index: $INDEX_NAME (will be auto-created)"
echo ""
echo "Update your .env file with these values:"
echo "AZURE_STORAGE_ACCOUNT_NAME=$STORAGE_ACCOUNT_NAME"
echo "AZURE_STORAGE_ACCOUNT_KEY=$STORAGE_KEY"
echo "AZURE_SEARCH_SERVICE_NAME=$SEARCH_SERVICE_NAME"
echo "AZURE_SEARCH_ADMIN_KEY=$SEARCH_KEY"
echo "AZURE_SEARCH_ENDPOINT=https://$SEARCH_SERVICE_NAME.search.windows.net"
echo ""
