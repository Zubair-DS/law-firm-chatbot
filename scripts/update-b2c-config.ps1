# Helper script to create app registrations once B2C tenant is ready
# Run this after manually creating the B2C tenant

param(
    [Parameter(Mandatory=$true)]
    [string]$TenantName,
    
    [Parameter(Mandatory=$true)]
    [string]$ClientId
)

Write-Host "Updating environment variables for B2C tenant: $TenantName" -ForegroundColor Green

# Update .env.local with the correct values
$envContent = @"
# Azure B2C Configuration - Generated $(Get-Date)
NEXT_PUBLIC_AUTH_MODE=b2c
NEXT_PUBLIC_AZURE_B2C_TENANT=$TenantName
NEXT_PUBLIC_AZURE_B2C_CLIENT_ID=$ClientId
NEXT_PUBLIC_AZURE_B2C_SIGNIN_POLICY=B2C_1_signin
NEXT_PUBLIC_AZURE_B2C_REDIRECT_URI=http://localhost:3000
NEXT_PUBLIC_AZURE_B2C_POST_LOGOUT_REDIRECT_URI=http://localhost:3000
"@

# Save to .env.local in frontend directory
$frontendPath = "frontend-nextjs"
if (Test-Path $frontendPath) {
    $envPath = Join-Path $frontendPath ".env.local"
    $envContent | Out-File -FilePath $envPath -Encoding utf8
    Write-Host "Environment variables saved to $envPath" -ForegroundColor Green
    
    Write-Host "`nGenerated configuration:" -ForegroundColor Yellow
    Get-Content $envPath
    
    Write-Host "`nNext steps:" -ForegroundColor Blue
    Write-Host "1. Ensure B2C user flow 'B2C_1_signin' is created" -ForegroundColor White
    Write-Host "2. cd frontend-nextjs" -ForegroundColor White
    Write-Host "3. npm run dev" -ForegroundColor White
    Write-Host "4. Test login at http://localhost:3000" -ForegroundColor White
} else {
    Write-Host "Frontend directory not found. Creating .env.local in current directory." -ForegroundColor Yellow
    $envContent | Out-File -FilePath ".env.local" -Encoding utf8
    Write-Host "Move .env.local to your frontend-nextjs directory" -ForegroundColor Yellow
}
