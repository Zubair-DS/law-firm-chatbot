# Azure App Service Deployment Script for Law Firm Chatbot (PowerShell)

Write-Host "🚀 Starting Azure App Service Deployment for Law Firm Chatbot" -ForegroundColor Green
Write-Host "=============================================================" -ForegroundColor Green

# Set variables
$RESOURCE_GROUP = "rg-integration-portal-mvp"
$APP_SERVICE_PLAN = "law-firm-chatbot-plan"
$WEB_APP_NAME = "law-firm-chatbot-app"
$LOCATION = "eastus"

Write-Host "📋 Deployment Configuration:" -ForegroundColor Yellow
Write-Host "  Resource Group: $RESOURCE_GROUP" -ForegroundColor White
Write-Host "  App Service Plan: $APP_SERVICE_PLAN" -ForegroundColor White
Write-Host "  Web App Name: $WEB_APP_NAME" -ForegroundColor White
Write-Host "  Location: $LOCATION" -ForegroundColor White
Write-Host ""

# Step 1: Check if App Service Plan exists
Write-Host "🔍 Checking if App Service Plan exists..." -ForegroundColor Cyan
$planExists = az appservice plan show --name $APP_SERVICE_PLAN --resource-group $RESOURCE_GROUP 2>$null
if ($planExists) {
    Write-Host "✅ App Service Plan '$APP_SERVICE_PLAN' already exists" -ForegroundColor Green
} else {
    Write-Host "📦 Creating App Service Plan..." -ForegroundColor Yellow
    az appservice plan create `
        --name $APP_SERVICE_PLAN `
        --resource-group $RESOURCE_GROUP `
        --location $LOCATION `
        --sku B1 `
        --is-linux
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ App Service Plan created successfully" -ForegroundColor Green
    } else {
        Write-Host "❌ Failed to create App Service Plan" -ForegroundColor Red
        exit 1
    }
}

# Step 2: Check if Web App exists
Write-Host ""
Write-Host "🔍 Checking if Web App exists..." -ForegroundColor Cyan
$webAppExists = az webapp show --name $WEB_APP_NAME --resource-group $RESOURCE_GROUP 2>$null
if ($webAppExists) {
    Write-Host "✅ Web App '$WEB_APP_NAME' already exists" -ForegroundColor Green
} else {
    Write-Host "🌐 Creating Web App..." -ForegroundColor Yellow
    az webapp create `
        --name $WEB_APP_NAME `
        --resource-group $RESOURCE_GROUP `
        --plan $APP_SERVICE_PLAN `
        --runtime "PYTHON|3.12"
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Web App created successfully" -ForegroundColor Green
    } else {
        Write-Host "❌ Failed to create Web App" -ForegroundColor Red
        exit 1
    }
}

# Step 3: Configure startup command
Write-Host ""
Write-Host "⚙️ Configuring startup command..." -ForegroundColor Cyan
az webapp config set `
    --name $WEB_APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --startup-file "python startup.py"

# Step 4: Set application settings
Write-Host ""
Write-Host "🔧 Configuring application settings..." -ForegroundColor Cyan
az webapp config appsettings set `
    --name $WEB_APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --settings "@azure-app-settings.json"

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Application settings configured" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to configure application settings" -ForegroundColor Red
    exit 1
}

# Step 5: Deploy the application
Write-Host ""
Write-Host "📤 Deploying application code..." -ForegroundColor Cyan
az webapp up `
    --name $WEB_APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --runtime "PYTHON|3.12" `
    --sku B1

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "🎉 Deployment completed successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "🌐 Your Law Firm Chatbot is now live at:" -ForegroundColor Yellow
    Write-Host "   https://$WEB_APP_NAME.azurewebsites.net" -ForegroundColor White
    Write-Host ""
    Write-Host "📋 Available endpoints:" -ForegroundColor Yellow
    Write-Host "   • Home: https://$WEB_APP_NAME.azurewebsites.net/" -ForegroundColor White
    Write-Host "   • Admin Dashboard: https://$WEB_APP_NAME.azurewebsites.net/admin" -ForegroundColor White
    Write-Host "   • Chat Interface: https://$WEB_APP_NAME.azurewebsites.net/chat" -ForegroundColor White
    Write-Host "   • API Documentation: https://$WEB_APP_NAME.azurewebsites.net/docs" -ForegroundColor White
    Write-Host ""
    Write-Host "🔧 To view logs: az webapp log tail --name $WEB_APP_NAME --resource-group $RESOURCE_GROUP" -ForegroundColor Cyan
} else {
    Write-Host "❌ Deployment failed" -ForegroundColor Red
    exit 1
}
