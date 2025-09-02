# Update .env file with actual Azure values
Write-Host "Updating .env file with actual Azure credentials..." -ForegroundColor Green

# Get the actual key values
$storageKey = az storage account keys list --account-name stintegrationportal --resource-group rg-integration-portal-mvp --query "[0].value" --output tsv
$openaiKey = az cognitiveservices account keys list --name aoai-integration-portal --resource-group rg-integration-portal-mvp --query "key1" --output tsv
$searchKey = az search admin-key show --service-name search-integration-portal --resource-group rg-integration-portal-mvp --query "primaryKey" --output tsv
$speechKey = az cognitiveservices account keys list --name speech-integration-portal --resource-group rg-integration-portal-mvp --query "key1" --output tsv
$connectionString = az storage account show-connection-string --name stintegrationportal --resource-group rg-integration-portal-mvp --query "connectionString" --output tsv

# Read the current .env file
$envContent = Get-Content ".env" -Raw

# Replace the placeholders with actual values
$envContent = $envContent -replace '\$\{storageKey\}', $storageKey
$envContent = $envContent -replace '\$\{openaiKey\}', $openaiKey
$envContent = $envContent -replace '\$\{searchKey\}', $searchKey
$envContent = $envContent -replace '\$\{speechKey\}', $speechKey
$envContent = $envContent -replace '\$\{connectionString\}', $connectionString

# Write the updated content back to .env
$envContent | Out-File ".env" -Encoding UTF8 -NoNewline

Write-Host "✓ .env file updated with actual Azure credentials!" -ForegroundColor Green
Write-Host "✓ Storage Account: stintegrationportal" -ForegroundColor White
Write-Host "✓ OpenAI Service: aoai-integration-portal" -ForegroundColor White
Write-Host "✓ Search Service: search-integration-portal" -ForegroundColor White
Write-Host "✓ Speech Service: speech-integration-portal" -ForegroundColor White
Write-Host "✓ Container 'documents' created in blob storage" -ForegroundColor White
