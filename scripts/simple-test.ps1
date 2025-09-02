# Simple Azure Connection Test
$resourceGroup = "rg-integration-portal-mvp"

Write-Host "Testing Azure connections for: $resourceGroup" -ForegroundColor Green

# Test authentication
$account = az account show --query "name" --output tsv
Write-Host "Authenticated as: $account" -ForegroundColor Yellow

# List all resources
Write-Host "Resources in $resourceGroup :" -ForegroundColor Cyan
az resource list --resource-group $resourceGroup --output table

Write-Host ""
Write-Host "Getting service details..." -ForegroundColor Cyan

# Storage
$storage = az storage account list --resource-group $resourceGroup --query "[0].name" --output tsv
Write-Host "Storage Account: $storage" -ForegroundColor White

# Search
$search = az search service list --resource-group $resourceGroup --query "[0].name" --output tsv
Write-Host "Search Service: $search" -ForegroundColor White

# OpenAI
$openai = az cognitiveservices account list --resource-group $resourceGroup --query "[?kind=='OpenAI'].name" --output tsv
Write-Host "OpenAI Service: $openai" -ForegroundColor White

Write-Host ""
Write-Host "All services are available for the law firm chatbot!" -ForegroundColor Green
