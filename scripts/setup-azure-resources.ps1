# Azure Setup Script for Law Firm Chatbot
# This script creates the necessary Azure resources for the chatbot

Write-Host "=== Setting up Azure resources for Law Firm Chatbot ===" -ForegroundColor Green

# Configuration
$resourceGroup = "rg-integration-portal-mvp"
$containerName = "documents"
$indexName = "law-firm-documents"

# Get storage account name
Write-Host "Getting storage account information..." -ForegroundColor Cyan
$storageAccountName = az storage account list --resource-group $resourceGroup --query "[0].name" --output tsv

if (-not $storageAccountName) {
    Write-Host "No storage account found in resource group $resourceGroup" -ForegroundColor Red
    exit 1
}

Write-Host "Using Storage Account: $storageAccountName" -ForegroundColor Yellow

# Get search service name
Write-Host "Getting search service information..." -ForegroundColor Cyan
$searchServiceName = az search service list --resource-group $resourceGroup --query "[0].name" --output tsv

if (-not $searchServiceName) {
    Write-Host "No search service found in resource group $resourceGroup" -ForegroundColor Red
    exit 1
}

Write-Host "Using Search Service: $searchServiceName" -ForegroundColor Yellow

# Get storage account key
Write-Host "Getting storage account key..." -ForegroundColor Cyan
$storageKey = az storage account keys list --account-name $storageAccountName --resource-group $resourceGroup --query "[0].value" --output tsv

# Create blob container for documents
Write-Host "Creating blob container '$containerName'..." -ForegroundColor Cyan
az storage container create `
    --name $containerName `
    --account-name $storageAccountName `
    --account-key $storageKey `
    --public-access off

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Blob container '$containerName' created successfully" -ForegroundColor Green
} else {
    Write-Host "⚠ Blob container may already exist or there was an error" -ForegroundColor Yellow
}

# Get search admin key
Write-Host "Getting search admin key..." -ForegroundColor Cyan
$searchKey = az search admin-key show --service-name $searchServiceName --resource-group $resourceGroup --query "primaryKey" --output tsv

# Get OpenAI information
Write-Host "Getting OpenAI service information..." -ForegroundColor Cyan
$openaiServiceName = az cognitiveservices account list --resource-group $resourceGroup --query "[?kind=='OpenAI'].name" --output tsv
$openaiKey = ""
$openaiEndpoint = ""

if ($openaiServiceName) {
    Write-Host "Using OpenAI Service: $openaiServiceName" -ForegroundColor Yellow
    $openaiKey = az cognitiveservices account keys list --name $openaiServiceName --resource-group $resourceGroup --query "key1" --output tsv
    $openaiEndpoint = "https://$openaiServiceName.openai.azure.com/"
}

# Get storage connection string
Write-Host "Getting storage connection string..." -ForegroundColor Cyan
$connectionString = az storage account show-connection-string --name $storageAccountName --resource-group $resourceGroup --query "connectionString" --output tsv

Write-Host ""
Write-Host "=== Azure Setup Complete ===" -ForegroundColor Green
Write-Host "Storage Container: $containerName" -ForegroundColor White
Write-Host "Search Index: $indexName (will be auto-created by the application)" -ForegroundColor White
Write-Host ""

Write-Host "=== Configuration Values ===" -ForegroundColor Green
Write-Host "Copy these values to your .env file:" -ForegroundColor Cyan
Write-Host ""
Write-Host "# Storage Configuration" -ForegroundColor Gray
Write-Host "AZURE_STORAGE_ACCOUNT_NAME=$storageAccountName" -ForegroundColor White
Write-Host "AZURE_STORAGE_ACCOUNT_KEY=$storageKey" -ForegroundColor White
Write-Host "AZURE_STORAGE_CONNECTION_STRING=$connectionString" -ForegroundColor White
Write-Host "AZURE_BLOB_CONTAINER_NAME=$containerName" -ForegroundColor White
Write-Host ""
Write-Host "# Search Configuration" -ForegroundColor Gray
Write-Host "AZURE_SEARCH_SERVICE_NAME=$searchServiceName" -ForegroundColor White
Write-Host "AZURE_SEARCH_ADMIN_KEY=$searchKey" -ForegroundColor White
Write-Host "AZURE_SEARCH_ENDPOINT=https://$searchServiceName.search.windows.net" -ForegroundColor White
Write-Host "AZURE_SEARCH_INDEX_NAME=$indexName" -ForegroundColor White

if ($openaiServiceName) {
    Write-Host ""
    Write-Host "# OpenAI Configuration" -ForegroundColor Gray
    Write-Host "AZURE_OPENAI_ENDPOINT=$openaiEndpoint" -ForegroundColor White
    Write-Host "AZURE_OPENAI_API_KEY=$openaiKey" -ForegroundColor White
}

Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Update your .env file with the values above" -ForegroundColor White
Write-Host "2. Install Python dependencies: pip install -r requirements.txt" -ForegroundColor White
Write-Host "3. Run the application: uvicorn app.main:app --reload" -ForegroundColor White
Write-Host ""
