# Azure App Service Deployment for Law Firm Chatbot

## Prerequisites
- Azure CLI installed and logged in
- Resource Group: rg-integration-portal-mvp
- Python 3.12 runtime

## Deployment Steps

### 1. Create App Service Plan
```bash
az appservice plan create \
  --name law-firm-chatbot-plan \
  --resource-group rg-integration-portal-mvp \
  --sku B1 \
  --is-linux
```

### 2. Create Web App
```bash
az webapp create \
  --name law-firm-chatbot-app \
  --resource-group rg-integration-portal-mvp \
  --plan law-firm-chatbot-plan \
  --runtime "PYTHON|3.12"
```

### 3. Configure App Settings
```bash
az webapp config appsettings set \
  --name law-firm-chatbot-app \
  --resource-group rg-integration-portal-mvp \
  --settings @azure-app-settings.json
```

### 4. Deploy Code
```bash
az webapp up \
  --name law-firm-chatbot-app \
  --resource-group rg-integration-portal-mvp \
  --runtime "PYTHON|3.12"
```

## Live URL
After deployment, the app will be available at:
https://law-firm-chatbot-app.azurewebsites.net
