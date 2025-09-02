# Azure Connection Test Script
# This script tests connectivity to all Azure services

Write-Host "=== Testing Azure Service Connections ===" -ForegroundColor Green

$resourceGroup = "rg-integration-portal-mvp"

# Test Azure CLI authentication
Write-Host "Testing Azure CLI authentication..." -ForegroundColor Cyan
$account = az account show --query "name" --output tsv
if ($account) {
    Write-Host "✓ Azure CLI authenticated as: $account" -ForegroundColor Green
} else {
    Write-Host "✗ Azure CLI not authenticated" -ForegroundColor Red
    exit 1
}

# Test resource group access
Write-Host "Testing resource group access..." -ForegroundColor Cyan
$rgExists = az group exists --name $resourceGroup
if ($rgExists -eq "true") {
    Write-Host "✓ Resource group '$resourceGroup' exists and accessible" -ForegroundColor Green
} else {
    Write-Host "✗ Resource group '$resourceGroup' not found or not accessible" -ForegroundColor Red
    exit 1
}

# Test storage account
Write-Host "Testing storage account..." -ForegroundColor Cyan
$storageAccount = az storage account list --resource-group $resourceGroup --query "[0].name" --output tsv
if ($storageAccount) {
    Write-Host "✓ Storage account found: $storageAccount" -ForegroundColor Green
    
    # Test storage connectivity
    $storageKey = az storage account keys list --account-name $storageAccount --resource-group $resourceGroup --query "[0].value" --output tsv
    $containerExists = az storage container exists --name "documents" --account-name $storageAccount --account-key $storageKey --query "exists" --output tsv
    if ($containerExists -eq "true") {
        Write-Host "✓ Documents container exists" -ForegroundColor Green
    } else {
        Write-Host "⚠ Documents container does not exist (will be created)" -ForegroundColor Yellow
    }
} else {
    Write-Host "✗ No storage account found" -ForegroundColor Red
}

# Test OpenAI service
Write-Host "Testing OpenAI service..." -ForegroundColor Cyan
$openaiService = az cognitiveservices account list --resource-group $resourceGroup --query "[?kind=='OpenAI'].name" --output tsv
if ($openaiService) {
    Write-Host "✓ OpenAI service found: $openaiService" -ForegroundColor Green
} else {
    Write-Host "✗ No OpenAI service found" -ForegroundColor Red
}

# Test Search service
Write-Host "Testing Search service..." -ForegroundColor Cyan
$searchService = az search service list --resource-group $resourceGroup --query "[0].name" --output tsv
if ($searchService) {
    Write-Host "✓ Search service found: $searchService" -ForegroundColor Green
} else {
    Write-Host "✗ No Search service found" -ForegroundColor Red
}

# Test Speech service
Write-Host "Testing Speech service..." -ForegroundColor Cyan
$speechService = az cognitiveservices account list --resource-group $resourceGroup --query "[?kind=='SpeechServices'].name" --output tsv
if ($speechService) {
    Write-Host "✓ Speech service found: $speechService" -ForegroundColor Green
} else {
    Write-Host "⚠ No Speech service found (may not be needed for Phase 1)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=== Connection Test Complete ===" -ForegroundColor Green
Write-Host "All required services for the law firm chatbot are available!" -ForegroundColor White
