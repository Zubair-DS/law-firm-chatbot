# Azure Resource Configuration Script for Law Firm Chatbot
# Run this script to gather all required configuration values

Write-Host "=== Law Firm Chatbot - Azure Resource Configuration ===" -ForegroundColor Green
Write-Host ""

$resourceGroup = "rg-integration-portal-mvp"

Write-Host "Resource Group: $resourceGroup" -ForegroundColor Yellow
Write-Host ""

# Get all resources in the resource group
Write-Host "Getting all resources in the resource group..." -ForegroundColor Cyan
$resources = az resource list --resource-group $resourceGroup --output json | ConvertFrom-Json

if ($resources.Count -eq 0) {
    Write-Host "No resources found in resource group $resourceGroup" -ForegroundColor Red
    exit 1
}

Write-Host "Found $($resources.Count) resources:" -ForegroundColor Green
foreach ($resource in $resources) {
    Write-Host "  - $($resource.name) ($($resource.type))" -ForegroundColor White
}
Write-Host ""

# Find specific services
$openaiService = $resources | Where-Object { $_.type -eq "Microsoft.CognitiveServices/accounts" -and $_.kind -eq "OpenAI" }
$speechService = $resources | Where-Object { $_.type -eq "Microsoft.CognitiveServices/accounts" -and $_.kind -eq "SpeechServices" }
$storageAccount = $resources | Where-Object { $_.type -eq "Microsoft.Storage/storageAccounts" }
$searchService = $resources | Where-Object { $_.type -eq "Microsoft.Search/searchServices" }

Write-Host "=== Azure OpenAI Service ===" -ForegroundColor Yellow
if ($openaiService) {
    Write-Host "Service Name: $($openaiService.name)" -ForegroundColor White
    Write-Host "Endpoint: https://$($openaiService.name).openai.azure.com/" -ForegroundColor White
    
    # Get API key
    Write-Host "Getting API key..." -ForegroundColor Cyan
    $openaiKey = az cognitiveservices account keys list --name $openaiService.name --resource-group $resourceGroup --query "key1" --output tsv
    Write-Host "API Key: $openaiKey" -ForegroundColor Green
    
    # List available models/deployments
    Write-Host "Available deployments:" -ForegroundColor Cyan
    az cognitiveservices account deployment list --name $openaiService.name --resource-group $resourceGroup --output table
} else {
    Write-Host "Azure OpenAI service not found!" -ForegroundColor Red
}
Write-Host ""

Write-Host "=== Azure Storage Account ===" -ForegroundColor Yellow
if ($storageAccount) {
    Write-Host "Storage Account Name: $($storageAccount.name)" -ForegroundColor White
    
    # Get storage account key
    Write-Host "Getting storage account key..." -ForegroundColor Cyan
    $storageKey = az storage account keys list --account-name $storageAccount.name --resource-group $resourceGroup --query "[0].value" --output tsv
    Write-Host "Storage Key: $storageKey" -ForegroundColor Green
    
    # Get connection string
    Write-Host "Getting connection string..." -ForegroundColor Cyan
    $connectionString = az storage account show-connection-string --name $storageAccount.name --resource-group $resourceGroup --query "connectionString" --output tsv
    Write-Host "Connection String: $connectionString" -ForegroundColor Green
} else {
    Write-Host "Azure Storage Account not found!" -ForegroundColor Red
}
Write-Host ""

Write-Host "=== Azure Cognitive Search ===" -ForegroundColor Yellow
if ($searchService) {
    Write-Host "Search Service Name: $($searchService.name)" -ForegroundColor White
    Write-Host "Endpoint: https://$($searchService.name).search.windows.net" -ForegroundColor White
    
    # Get admin key
    Write-Host "Getting admin key..." -ForegroundColor Cyan
    $searchKey = az search admin-key show --service-name $searchService.name --resource-group $resourceGroup --query "primaryKey" --output tsv
    Write-Host "Admin Key: $searchKey" -ForegroundColor Green
} else {
    Write-Host "Azure Cognitive Search service not found!" -ForegroundColor Red
}
Write-Host ""

Write-Host "=== Azure Speech Service ===" -ForegroundColor Yellow
if ($speechService) {
    Write-Host "Speech Service Name: $($speechService.name)" -ForegroundColor White
    Write-Host "Region: $($speechService.location)" -ForegroundColor White
    
    # Get API key
    Write-Host "Getting API key..." -ForegroundColor Cyan
    $speechKey = az cognitiveservices account keys list --name $speechService.name --resource-group $resourceGroup --query "key1" --output tsv
    Write-Host "API Key: $speechKey" -ForegroundColor Green
} else {
    Write-Host "Azure Speech service not found!" -ForegroundColor Red
}
Write-Host ""

Write-Host "=== Configuration Summary ===" -ForegroundColor Green
Write-Host "Copy these values to your .env file:" -ForegroundColor Cyan
Write-Host ""

if ($openaiService) {
    Write-Host "AZURE_OPENAI_ENDPOINT=https://$($openaiService.name).openai.azure.com/" -ForegroundColor White
    Write-Host "AZURE_OPENAI_API_KEY=$openaiKey" -ForegroundColor White
}

if ($storageAccount) {
    Write-Host "AZURE_STORAGE_ACCOUNT_NAME=$($storageAccount.name)" -ForegroundColor White
    Write-Host "AZURE_STORAGE_ACCOUNT_KEY=$storageKey" -ForegroundColor White
    Write-Host "AZURE_STORAGE_CONNECTION_STRING=$connectionString" -ForegroundColor White
}

if ($searchService) {
    Write-Host "AZURE_SEARCH_SERVICE_NAME=$($searchService.name)" -ForegroundColor White
    Write-Host "AZURE_SEARCH_ADMIN_KEY=$searchKey" -ForegroundColor White
    Write-Host "AZURE_SEARCH_ENDPOINT=https://$($searchService.name).search.windows.net" -ForegroundColor White
}

if ($speechService) {
    Write-Host "AZURE_SPEECH_KEY=$speechKey" -ForegroundColor White
    Write-Host "AZURE_SPEECH_REGION=$($speechService.location)" -ForegroundColor White
}

Write-Host ""
Write-Host "Script completed!" -ForegroundColor Green
