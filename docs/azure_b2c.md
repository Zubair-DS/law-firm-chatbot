# Azure AD B2C Provisioning & Integration Guide

This guide walks through provisioning Azure AD B2C resources and wiring them into the frontend already configured for conditional B2C usage.

---
## 1. Create (or Link) a B2C Tenant
1. Azure Portal: Search for **Azure AD B2C**.
2. Click **Create a new Azure AD B2C Tenant** (or **Link** if it already exists).
3. Record your tenant name (e.g. `yourtenant`) and primary domain `yourtenant.onmicrosoft.com`.

---
## 2. Register Frontend SPA Application
1. Inside the B2C tenant directory (switch directory in portal top-right).
2. Azure AD B2C > **App registrations** > **New registration**.
3. Name: `law-firm-frontend`.
4. Supported account types: *Accounts in this organizational directory only*.
5. Redirect URI: `Single-page application (SPA)` – add:
   - `http://localhost:3000`
   - Your production URL `https://app.example.com` (add later if not ready).
6. Leave implicit grant unchecked (MSAL uses Auth Code + PKCE automatically).
7. Register and copy **Application (client) ID** -> `.env.local` as `NEXT_PUBLIC_AZURE_B2C_CLIENT_ID`.

### (Optional) Enable Logout URL
Portal > App > **Authentication** > Front-channel logout URL (not required for SPA) – optional.

---
## 3. (Optional) Register Backend API Application
If you want API calls secured with B2C-issued access tokens:
1. New registration: Name `law-firm-api` (Web/API type).
2. Expose an API > **Set Application ID URI** (e.g. `https://yourtenant.onmicrosoft.com/law-firm-api`).
3. Add Scope: `api.read` (Admin consent *Granted for <tenant>*).
4. Add the resulting scope (full URI) to `.env.local` as `NEXT_PUBLIC_AZURE_B2C_API_SCOPE`.
5. In **API permissions** for the frontend app: Add permission > My APIs > select `law-firm-api` > add `api.read` and grant admin consent.

---
## 4. Create User Flows (Policies)
Portal > Azure AD B2C > **User flows** > **New user flow**:
1. Choose *Sign up and sign in*. Name: `B2C_1_signin`.
2. Identity providers: Email signup (and others if configured). Continue.
3. User attributes & claims: Select: `Email`, `Display Name`, `Given Name`, `Surname` (add more as needed). Create.
4. (Optional) Create additional flows:
   - Password reset: `B2C_1_passwordreset` (type: Password reset)
   - Profile edit: `B2C_1_profile`

Record sign-in policy name for `.env.local`: `NEXT_PUBLIC_AZURE_B2C_SIGNIN_POLICY`.

---
## 5. Token Claims (Roles / Groups)
If you need roles:
1. Define **App Roles** in the *manifest* of the API / frontend app (Portal > App > Manifest > `appRoles`).
2. Assign roles to users/groups.
3. Include `roles` claim by editing the user flow (Token claims > select Roles).

---
## 6. Environment Variables (.env.local)
Create or update `frontend-nextjs/.env.local`:
```
NEXT_PUBLIC_AUTH_MODE=b2c
NEXT_PUBLIC_AZURE_B2C_TENANT=yourtenant
NEXT_PUBLIC_AZURE_B2C_CLIENT_ID=<frontend_client_id>
NEXT_PUBLIC_AZURE_B2C_SIGNIN_POLICY=B2C_1_signin
# Optional if API scope exposed; otherwise leave blank or remove
NEXT_PUBLIC_AZURE_B2C_API_SCOPE=https://yourtenant.onmicrosoft.com/law-firm-api/api.read
NEXT_PUBLIC_AZURE_B2C_REDIRECT_URI=http://localhost:3000
NEXT_PUBLIC_AZURE_B2C_POST_LOGOUT_REDIRECT_URI=http://localhost:3000
```
Restart dev server after changes.

---
## 7. Testing the Flow
1. Run frontend: `npm run dev`.
2. Ensure `NEXT_PUBLIC_AUTH_MODE=b2c`.
3. Navigate to `http://localhost:3000` -> Click Sign In -> B2C popup appears.
4. Complete sign-up/sign-in. App should show user name via `AzureB2CProvider`.

---
## 8. Production Hardening Checklist
| Area | Action |
|------|--------|
| Token Storage | Use `sessionStorage` if you prefer shorter persistence; current config = localStorage. |
| Popup vs Redirect | Consider `loginRedirect` for mobile browsers / blockers. |
| Refresh Strategy | MSAL handles refresh silently; ensure user flow includes offline_access if refresh needed. |
| Roles | Use app roles / groups and map in UI. |
| Error Handling | Add UI for msal error codes (AADB2C90118 password reset, etc.). |
| CSP | Update Content-Security-Policy to allow `https://login.microsoftonline.com` & `https://{tenant}.b2clogin.com`. |
| Logging | Adjust msal logger level in `azureB2CConfig.ts`. |

---
## 9. Optional: Password Reset Handling
If using a separate password reset policy (e.g., user clicks "Forgot password"):
MSAL error code `AADB2C90118` can be trapped; then invoke `loginPopup` with the password reset policy authority.

Pseudo:
```ts
import { b2cPolicies } from '@/auth/azureB2CConfig';

try {
  await instance.loginPopup(loginRequest);
} catch (e: any) {
  if (e.errorMessage?.includes('AADB2C90118')) {
    await instance.loginPopup({ ...loginRequest, authority: b2cPolicies.authorities.passwordReset.authority });
  }
}
```
Add password reset policy definition to `b2cPolicies` when you create it.

---
## 10. Cleanup
To remove B2C resources: Delete the B2C tenant (cannot be undone) and remove app registrations + env vars.

---
## 11. Troubleshooting
| Symptom | Cause | Fix |
|---------|-------|-----|
| Popup blocked | Browser blocks popups | Switch to redirect or allow popups for localhost |
| No roles claim | Roles not selected in user flow | Edit user flow > Token claims |
| acquireTokenSilent fails | No active account or scope mismatch | Ensure `instance.setActiveAccount` after login & scopes correct |
| 401 on API | API app not granted permission | Grant admin consent in frontend app permissions |

---
**You now have Azure AD B2C provisioning fully documented and integrated.**
