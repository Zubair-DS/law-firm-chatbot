@echo off
echo === Law Firm Chatbot - Azure Resource Configuration ===
echo.

set RESOURCE_GROUP=rg-integration-portal-mvp

echo Resource Group: %RESOURCE_GROUP%
echo.

echo === Listing all resources ===
az resource list --resource-group %RESOURCE_GROUP% --output table

echo.
echo === Cognitive Services (OpenAI, Speech) ===
az cognitiveservices account list --resource-group %RESOURCE_GROUP% --output table

echo.
echo === Storage Accounts ===
az storage account list --resource-group %RESOURCE_GROUP% --output table

echo.
echo === Search Services ===
az search service list --resource-group %RESOURCE_GROUP% --output table

echo.
echo === Getting OpenAI Configuration ===
for /f "tokens=*" %%i in ('az cognitiveservices account list --resource-group %RESOURCE_GROUP% --query "[?kind==''OpenAI''].name" --output tsv') do (
    set OPENAI_NAME=%%i
    echo OpenAI Service Name: %%i
    echo Endpoint: https://%%i.openai.azure.com/
    echo Getting API Key...
    az cognitiveservices account keys list --name %%i --resource-group %RESOURCE_GROUP% --query "key1" --output tsv
)

echo.
echo === Getting Storage Configuration ===
for /f "tokens=*" %%i in ('az storage account list --resource-group %RESOURCE_GROUP% --query "[].name" --output tsv') do (
    set STORAGE_NAME=%%i
    echo Storage Account Name: %%i
    echo Getting Storage Key...
    az storage account keys list --account-name %%i --resource-group %RESOURCE_GROUP% --query "[0].value" --output tsv
)

echo.
echo === Getting Search Configuration ===
for /f "tokens=*" %%i in ('az search service list --resource-group %RESOURCE_GROUP% --query "[].name" --output tsv') do (
    set SEARCH_NAME=%%i
    echo Search Service Name: %%i
    echo Endpoint: https://%%i.search.windows.net
    echo Getting Admin Key...
    az search admin-key show --service-name %%i --resource-group %RESOURCE_GROUP% --query "primaryKey" --output tsv
)

echo.
echo Configuration gathering complete!
pause
