#!/bin/bash
# Azure App Service Deployment Script for Law Firm Chatbot

echo "🚀 Starting Azure App Service Deployment for Law Firm Chatbot"
echo "============================================================="

# Set variables
RESOURCE_GROUP="rg-integration-portal-mvp"
APP_SERVICE_PLAN="law-firm-chatbot-plan"
WEB_APP_NAME="law-firm-chatbot-app"
LOCATION="eastus"

echo "📋 Deployment Configuration:"
echo "  Resource Group: $RESOURCE_GROUP"
echo "  App Service Plan: $APP_SERVICE_PLAN"
echo "  Web App Name: $WEB_APP_NAME"
echo "  Location: $LOCATION"
echo ""

# Step 1: Check if App Service Plan exists
echo "🔍 Checking if App Service Plan exists..."
if az appservice plan show --name $APP_SERVICE_PLAN --resource-group $RESOURCE_GROUP &>/dev/null; then
    echo "✅ App Service Plan '$APP_SERVICE_PLAN' already exists"
else
    echo "📦 Creating App Service Plan..."
    az appservice plan create \
        --name $APP_SERVICE_PLAN \
        --resource-group $RESOURCE_GROUP \
        --location $LOCATION \
        --sku B1 \
        --is-linux
    
    if [ $? -eq 0 ]; then
        echo "✅ App Service Plan created successfully"
    else
        echo "❌ Failed to create App Service Plan"
        exit 1
    fi
fi

# Step 2: Check if Web App exists
echo ""
echo "🔍 Checking if Web App exists..."
if az webapp show --name $WEB_APP_NAME --resource-group $RESOURCE_GROUP &>/dev/null; then
    echo "✅ Web App '$WEB_APP_NAME' already exists"
else
    echo "🌐 Creating Web App..."
    az webapp create \
        --name $WEB_APP_NAME \
        --resource-group $RESOURCE_GROUP \
        --plan $APP_SERVICE_PLAN \
        --runtime "PYTHON|3.12"
    
    if [ $? -eq 0 ]; then
        echo "✅ Web App created successfully"
    else
        echo "❌ Failed to create Web App"
        exit 1
    fi
fi

# Step 3: Configure startup command
echo ""
echo "⚙️ Configuring startup command..."
az webapp config set \
    --name $WEB_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --startup-file "python startup.py"

# Step 4: Set application settings
echo ""
echo "🔧 Configuring application settings..."
az webapp config appsettings set \
    --name $WEB_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --settings @azure-app-settings.json

if [ $? -eq 0 ]; then
    echo "✅ Application settings configured"
else
    echo "❌ Failed to configure application settings"
    exit 1
fi

# Step 5: Deploy the application
echo ""
echo "📤 Deploying application code..."
az webapp up \
    --name $WEB_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --runtime "PYTHON|3.12" \
    --sku B1

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 Deployment completed successfully!"
    echo ""
    echo "🌐 Your Law Firm Chatbot is now live at:"
    echo "   https://$WEB_APP_NAME.azurewebsites.net"
    echo ""
    echo "📋 Available endpoints:"
    echo "   • Home: https://$WEB_APP_NAME.azurewebsites.net/"
    echo "   • Admin Dashboard: https://$WEB_APP_NAME.azurewebsites.net/admin"
    echo "   • Chat Interface: https://$WEB_APP_NAME.azurewebsites.net/chat"
    echo "   • API Documentation: https://$WEB_APP_NAME.azurewebsites.net/docs"
    echo ""
    echo "🔧 To view logs: az webapp log tail --name $WEB_APP_NAME --resource-group $RESOURCE_GROUP"
else
    echo "❌ Deployment failed"
    exit 1
fi
