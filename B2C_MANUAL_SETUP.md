# Azure B2C Manual Provisioning Guide

## Step 1: Create B2C Tenant (Azure Portal)

1. Open [Azure Portal](https://portal.azure.com)
2. Search for "Azure AD B2C" in the top search bar
3. Click "Create a new Azure AD B2C Tenant"
4. Choose "Create a new Azure AD B2C tenant"
5. Fill in:
   - Organization name: `Law Firm B2C`
   - Initial domain name: `lawfirmb2c8269` (or similar unique name)
   - Country/Region: `United States`
6. Click "Create"
7. Wait for tenant creation (may take a few minutes)
8. Once created, click "Switch to your new tenant" or use the directory switcher

## Step 2: Register Frontend Application

1. In the B2C tenant, go to "Azure AD B2C" -> "App registrations"
2. Click "New registration"
3. Fill in:
   - Name: `law-firm-frontend`
   - Supported account types: `Accounts in this organizational directory only`
   - Redirect URI: Select `Single-page application (SPA)` and enter `http://localhost:3000`
4. Click "Register"
5. **Copy the Application (client) ID** - you'll need this for the .env file

## Step 3: Configure Frontend App

1. In your app registration, go to "Authentication"
2. Add additional redirect URIs if needed:
   - `https://localhost:3000` (for HTTPS local dev)
   - Your production URL when ready
3. Under "Implicit grant and hybrid flows", ensure nothing is checked (we use Auth Code + PKCE)

## Step 4: Create User Flow

1. Go to "Azure AD B2C" -> "User flows"
2. Click "New user flow"
3. Select "Sign up and sign in" -> "Recommended" version
4. Name: `signin` (will become `B2C_1_signin`)
5. Identity providers: Check "Email signup"
6. User attributes and token claims:
   - Select: `Email Address`, `Display Name`, `Given Name`, `Surname`
7. Click "Create"

## Step 5: Update Environment Variables

Replace the values in `.env.local` with your actual values:

```env
NEXT_PUBLIC_AUTH_MODE=b2c
NEXT_PUBLIC_AZURE_B2C_TENANT=your-tenant-name
NEXT_PUBLIC_AZURE_B2C_CLIENT_ID=your-client-id-from-step2
NEXT_PUBLIC_AZURE_B2C_SIGNIN_POLICY=B2C_1_signin
NEXT_PUBLIC_AZURE_B2C_REDIRECT_URI=http://localhost:3000
NEXT_PUBLIC_AZURE_B2C_POST_LOGOUT_REDIRECT_URI=http://localhost:3000
```

## Step 6: Test the Integration

1. Navigate to the `frontend-nextjs` directory
2. Run `npm run dev`
3. Open `http://localhost:3000`
4. Click the login button - should open Azure B2C popup
5. Complete sign-up/sign-in process

## Troubleshooting

- If popup is blocked: Allow popups for localhost or switch to redirect mode
- If authentication fails: Check tenant name and client ID in .env.local
- If user flow not found: Ensure it's named exactly `B2C_1_signin`

## Optional: API Application (Advanced)

If you need API protection:

1. Create another app registration named `law-firm-api`
2. Go to "Expose an API" -> "Set Application ID URI"
3. Use format: `https://your-tenant.onmicrosoft.com/law-firm-api`
4. Add scope: `api.read`
5. In frontend app, go to "API permissions" -> "Add permission" -> "My APIs"
6. Select your API app and grant the scope
7. Add the full scope to .env.local as `NEXT_PUBLIC_AZURE_B2C_API_SCOPE`

---

**Important URLs:**
- B2C Portal: https://portal.azure.com/#view/Microsoft_AAD_B2CAdmin
- App Registrations: https://portal.azure.com/#view/Microsoft_AAD_B2CAdmin/TenantManagementMenuBlade/~/registeredApps
- User Flows: https://portal.azure.com/#view/Microsoft_AAD_B2CAdmin/TenantManagementMenuBlade/~/UserFlows
