# Azure B2C Provisioning Script
# This script automates the provisioning steps from azure_b2c.md

param(
    [Parameter(Mandatory=$true)]
    [string]$TenantName,
    
    [Parameter(Mandatory=$false)]
    [string]$ResourceGroup = "law-firm-b2c-rg",
    
    [Parameter(Mandatory=$false)]
    [string]$Location = "East US"
)

Write-Host "🚀 Starting Azure B2C Provisioning for Law Firm Chatbot" -ForegroundColor Green
Write-Host "Tenant Name: $TenantName" -ForegroundColor Yellow

# Step 1: Check if B2C tenant exists or needs manual creation
Write-Host "`n📋 Step 1: B2C Tenant Setup" -ForegroundColor Blue
Write-Host "⚠️  Note: B2C tenant creation often requires manual steps in Azure Portal" -ForegroundColor Yellow
Write-Host "If tenant doesn't exist, please create it manually:" -ForegroundColor Yellow
Write-Host "1. Go to Azure Portal -> Azure AD B2C" -ForegroundColor White
Write-Host "2. Create new B2C tenant with name: $TenantName" -ForegroundColor White
Write-Host "3. Switch to the new B2C directory in portal" -ForegroundColor White

# Check current tenant
$currentTenant = az account show --query tenantId -o tsv
Write-Host "Current tenant: $currentTenant" -ForegroundColor Gray

# Step 2: Register Frontend SPA Application
Write-Host "`n📱 Step 2: Register Frontend SPA Application" -ForegroundColor Blue

$frontendAppName = "law-firm-frontend"
$redirectUris = @("http://localhost:3000", "https://localhost:3000")

Write-Host "Creating SPA application: $frontendAppName" -ForegroundColor Gray

# Create the SPA app registration
try {
    $frontendApp = az ad app create `
        --display-name $frontendAppName `
        --sign-in-audience "AzureADMyOrg" `
        --spa-redirect-uris ($redirectUris -join " ") `
        --query "{appId:appId,objectId:id}" -o json | ConvertFrom-Json
    
    Write-Host "✅ Frontend app created successfully" -ForegroundColor Green
    Write-Host "   App ID: $($frontendApp.appId)" -ForegroundColor White
    
    # Store the client ID for later use
    $clientId = $frontendApp.appId
} catch {
    Write-Host "❌ Failed to create frontend app: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Please create manually in Azure Portal -> Azure AD B2C -> App registrations" -ForegroundColor Yellow
}

# Step 3: Register Backend API Application (Optional)
Write-Host "`n🔧 Step 3: Register Backend API Application" -ForegroundColor Blue

$apiAppName = "law-firm-api"
$apiScope = "api.read"

try {
    # Create API app registration
    $apiApp = az ad app create `
        --display-name $apiAppName `
        --sign-in-audience "AzureADMyOrg" `
        --query "{appId:appId,objectId:id}" -o json | ConvertFrom-Json
    
    Write-Host "✅ API app created successfully" -ForegroundColor Green
    Write-Host "   App ID: $($apiApp.appId)" -ForegroundColor White
    
    # Set Application ID URI
    $applicationIdUri = "https://$TenantName.onmicrosoft.com/$apiAppName"
    az ad app update --id $apiApp.appId --identifier-uris $applicationIdUri
    
    # Create API scope
    $scopeDefinition = @{
        api = @{
            oauth2PermissionScopes = @(
                @{
                    adminConsentDescription = "Read access to law firm API"
                    adminConsentDisplayName = "Read API"
                    id = [System.Guid]::NewGuid().ToString()
                    isEnabled = $true
                    type = "User"
                    userConsentDescription = "Read access to law firm API"
                    userConsentDisplayName = "Read API"
                    value = $apiScope
                }
            )
        }
    } | ConvertTo-Json -Depth 10 -Compress
    
    # Update the app with the scope
    az ad app update --id $apiApp.appId --set $scopeDefinition
    
    $fullApiScope = "$applicationIdUri/$apiScope"
    Write-Host "✅ API scope created: $fullApiScope" -ForegroundColor Green
    
} catch {
    Write-Host "❌ Failed to create API app: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "This is optional - you can skip API app for now" -ForegroundColor Yellow
}

# Step 4: Create User Flows (Manual step required)
Write-Host "`n👤 Step 4: Create User Flows (Manual Step Required)" -ForegroundColor Blue
Write-Host "⚠️  User flows must be created manually in Azure Portal:" -ForegroundColor Yellow
Write-Host "1. Go to Azure AD B2C -> User flows -> New user flow" -ForegroundColor White
Write-Host "2. Select 'Sign up and sign in' -> Version: Recommended" -ForegroundColor White
Write-Host "3. Name: B2C_1_signin" -ForegroundColor White
Write-Host "4. Identity providers: Email signup" -ForegroundColor White
Write-Host "5. User attributes: Email, Display Name, Given Name, Surname" -ForegroundColor White
Write-Host "6. Create the flow" -ForegroundColor White

# Step 5: Generate Environment Variables
Write-Host "`n🔧 Step 5: Generate Environment Variables" -ForegroundColor Blue

$envContent = @"
# Azure B2C Configuration
NEXT_PUBLIC_AUTH_MODE=b2c
NEXT_PUBLIC_AZURE_B2C_TENANT=$TenantName
NEXT_PUBLIC_AZURE_B2C_CLIENT_ID=$clientId
NEXT_PUBLIC_AZURE_B2C_SIGNIN_POLICY=B2C_1_signin
NEXT_PUBLIC_AZURE_B2C_REDIRECT_URI=http://localhost:3000
NEXT_PUBLIC_AZURE_B2C_POST_LOGOUT_REDIRECT_URI=http://localhost:3000
"@

if ($fullApiScope) {
    $envContent += "`nNEXT_PUBLIC_AZURE_B2C_API_SCOPE=$fullApiScope"
}

# Save to .env.local file
$envPath = ".env.local"
$envContent | Out-File -FilePath $envPath -Encoding utf8
Write-Host "✅ Environment variables saved to $envPath" -ForegroundColor Green

# Display the environment variables
Write-Host "`n📝 Environment Variables:" -ForegroundColor Blue
Write-Host $envContent -ForegroundColor Gray

# Summary
Write-Host "`n🎉 Provisioning Complete!" -ForegroundColor Green
Write-Host "`nNext Steps:" -ForegroundColor Blue
Write-Host "1. ✅ App registrations created" -ForegroundColor White
Write-Host "2. ⚠️  Create user flows manually (see Step 4 above)" -ForegroundColor Yellow
Write-Host "3. ✅ Environment variables generated" -ForegroundColor White
Write-Host "4. 🚀 Run 'npm run dev' to test the integration" -ForegroundColor White

Write-Host "`n🔗 Useful Links:" -ForegroundColor Blue
Write-Host "Azure B2C Portal: https://portal.azure.com/#view/Microsoft_AAD_B2CAdmin" -ForegroundColor White
Write-Host "App Registrations: https://portal.azure.com/#view/Microsoft_AAD_B2CAdmin/TenantManagementMenuBlade/~/registeredApps" -ForegroundColor White
Write-Host "User Flows: https://portal.azure.com/#view/Microsoft_AAD_B2CAdmin/TenantManagementMenuBlade/~/UserFlows" -ForegroundColor White
