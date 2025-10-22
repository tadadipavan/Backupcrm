# Azure AD Setup Guide for CRM Application

This guide will walk you through setting up Azure AD App Registration for Microsoft Graph API integration.

## 🎯 Overview

You need to:
1. Create an Azure AD App Registration
2. Configure API Permissions
3. Generate Client Secret
4. Set Redirect URIs
5. Configure your `.env` file

---

## 📝 Step 1: Create Azure AD App Registration

### 1.1 Navigate to Azure Portal
1. Go to [Azure Portal](https://portal.azure.com)
2. Sign in with your Microsoft account
3. Search for **"Azure Active Directory"** or **"Microsoft Entra ID"**
4. Click on **"App registrations"** in the left menu
5. Click **"+ New registration"**

### 1.2 Register the Application
Fill in the following:
- **Name**: `CRM Application` (or any name you prefer)
- **Supported account types**: 
  - Select **"Accounts in this organizational directory only (Single tenant)"**
  - OR **"Accounts in any organizational directory (Multi-tenant)"** if needed
- **Redirect URI**: 
  - Platform: **Web**
  - URI: `http://localhost:8000/auth/callback`
- Click **"Register"**

### 1.3 Note Down Important Values
After registration, you'll see the **Overview** page. Copy these values:

```
Application (client) ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
Directory (tenant) ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

**Save these for your `.env` file!**

---

## 🔑 Step 2: Create Client Secret

### 2.1 Generate Secret
1. In your App Registration, click **"Certificates & secrets"** (left menu)
2. Click **"+ New client secret"**
3. Description: `CRM App Secret`
4. Expires: Choose **"24 months"** (or your preference)
5. Click **"Add"**

### 2.2 Copy the Secret Value
⚠️ **IMPORTANT**: Copy the **Value** (not the Secret ID) immediately!
```
Secret Value: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**You can only see this once! Save it now for your `.env` file!**

---

## 🔐 Step 3: Configure API Permissions

### 3.1 Add Microsoft Graph Permissions
1. Click **"API permissions"** (left menu)
2. Click **"+ Add a permission"**
3. Select **"Microsoft Graph"**
4. Select **"Delegated permissions"**

### 3.2 Add Required Permissions
Search and add the following permissions:

#### **User Permissions**
- ✅ `User.Read` - Sign in and read user profile

#### **Mail Permissions**
- ✅ `Mail.Read` - Read user mail
- ✅ `Mail.ReadWrite` - Read and write access to user mail
- ✅ `Mail.Send` - Send mail as a user

#### **Optional but Recommended**
- ✅ `offline_access` - Maintain access to data (for refresh tokens)
  - This is usually auto-added when using OAuth flow

### 3.3 Grant Admin Consent
1. After adding all permissions, click **"Grant admin consent for [Your Organization]"**
2. Click **"Yes"** to confirm
3. You should see green checkmarks ✅ in the "Status" column

**Final Permissions List:**
```
Microsoft Graph (Delegated permissions)
├── User.Read
├── Mail.Read
├── Mail.ReadWrite
├── Mail.Send
└── offline_access (automatic)
```

---

## 🌐 Step 4: Configure Redirect URIs

### 4.1 Add Additional Redirect URIs (if needed)
1. Click **"Authentication"** (left menu)
2. Under **"Platform configurations"** → **"Web"**
3. Ensure these URIs are listed:
   - `http://localhost:8000/auth/callback` (development)
   - Add production URL when deploying: `https://yourdomain.com/auth/callback`

### 4.2 Configure Advanced Settings
Scroll down to **"Advanced settings"**:
- **Allow public client flows**: Leave as **"No"** (we're using confidential client)
- **Supported account types**: Keep as configured in Step 1.2

---

## 📄 Step 5: Configure Your `.env` File

### 5.1 Open Your Backend `.env` File
```bash
cd /Users/pavanthadari/Downloads/untitled\ folder/backend
nano .env  # or use any text editor
```

### 5.2 Fill in the Azure Values
Replace the values with the ones you copied:

```bash
# ============================================
# AZURE AD CONFIGURATION
# ============================================
AZURE_CLIENT_ID=your-application-client-id-here
AZURE_TENANT_ID=your-directory-tenant-id-here
AZURE_CLIENT_SECRET=your-client-secret-value-here
AZURE_REDIRECT_URI=http://localhost:8000/auth/callback

# ============================================
# EMAIL CONFIGURATION
# ============================================
MAILBOX_EMAIL=your-work-email@company.com
INBOX_SYNC_INTERVAL=60

# ============================================
# DATABASE
# ============================================
DATABASE_URL=sqlite+aiosqlite:///./crm_database.db

# ============================================
# AI SERVICES (Optional)
# ============================================
# Groq (Free - Recommended)
GROQ_API_KEY=your-groq-api-key-here
GROQ_MODEL=llama-3.1-8b-instant

# OpenAI (Paid)
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-3.5-turbo

# ============================================
# APPLICATION SETTINGS
# ============================================
ENVIRONMENT=development
LOG_LEVEL=INFO
```

### 5.3 Example with Real Format
```bash
# Example (DO NOT USE THESE VALUES - They're fake)
AZURE_CLIENT_ID=a1b2c3d4-e5f6-7890-abcd-ef1234567890
AZURE_TENANT_ID=12345678-90ab-cdef-1234-567890abcdef
AZURE_CLIENT_SECRET=abc~XYZ123.456-789_DefGhiJkl
AZURE_REDIRECT_URI=http://localhost:8000/auth/callback
MAILBOX_EMAIL=john.doe@yourcompany.com
```

---

## 🧪 Step 6: Test Your Configuration

### 6.1 Verify Environment Variables
Run this command to check (hides sensitive values):
```bash
cd backend
source .venv/bin/activate
python -c "
from app.config import settings
print('✅ AZURE_CLIENT_ID:', settings.AZURE_CLIENT_ID[:8] + '...' if settings.AZURE_CLIENT_ID else '❌ NOT SET')
print('✅ AZURE_TENANT_ID:', settings.AZURE_TENANT_ID[:8] + '...' if settings.AZURE_TENANT_ID else '❌ NOT SET')
print('✅ AZURE_CLIENT_SECRET:', '***' if settings.AZURE_CLIENT_SECRET else '❌ NOT SET')
print('✅ AZURE_REDIRECT_URI:', settings.AZURE_REDIRECT_URI if settings.AZURE_REDIRECT_URI else '❌ NOT SET')
print('✅ MAILBOX_EMAIL:', settings.MAILBOX_EMAIL if settings.MAILBOX_EMAIL else '❌ NOT SET')
"
```

### 6.2 Test Authentication Flow
1. Start your backend server:
   ```bash
   cd backend
   source .venv/bin/activate
   uvicorn main:app --reload --port 8000
   ```

2. Open browser and visit:
   ```
   http://localhost:8000/auth/login
   ```

3. You should be redirected to Microsoft login page
4. Sign in with your work account
5. Grant permissions when prompted
6. You'll be redirected back to `http://localhost:5001?auth=success&email=your-email`

### 6.3 Verify Token Storage
Check if user was created in database:
```bash
cd backend
sqlite3 crm_database.db "SELECT email, azure_id FROM users;"
```

---

## 📊 Microsoft Graph API Scopes Explained

### What Each Permission Does:

| Permission | Scope String | What It Allows |
|-----------|-------------|----------------|
| **User.Read** | `User.Read` | Read basic user profile (name, email) |
| **Mail.Read** | `Mail.Read` | Read emails from user's mailbox |
| **Mail.ReadWrite** | `Mail.ReadWrite` | Read, update, and delete emails |
| **Mail.Send** | `Mail.Send` | Send emails on behalf of user |
| **offline_access** | `offline_access` | Get refresh tokens for long-term access |

### How Our App Uses These:

```python
# User.Read
GET https://graph.microsoft.com/v1.0/me
# Returns: { "mail": "user@company.com", "displayName": "John Doe" }

# Mail.Read / Mail.ReadWrite
GET https://graph.microsoft.com/v1.0/me/messages
# Returns: List of emails with attachments

# Mail.Send
POST https://graph.microsoft.com/v1.0/me/sendMail
# Sends acknowledgment emails to candidates
```

---

## 🔧 Common Issues & Solutions

### Issue 1: "AADSTS65001: The user or administrator has not consented"
**Solution:** 
1. Go to **API permissions** in Azure portal
2. Click **"Grant admin consent for [Organization]"**
3. Try logging in again

### Issue 2: "redirect_uri_mismatch"
**Solution:**
1. Verify `AZURE_REDIRECT_URI` in `.env` matches exactly what's in Azure portal
2. Check **Authentication** → **Redirect URIs** in Azure portal
3. Must be exactly: `http://localhost:8000/auth/callback`

### Issue 3: "Invalid client secret"
**Solution:**
1. The secret expires! Check expiration in Azure portal
2. Generate a new secret if expired
3. Update `AZURE_CLIENT_SECRET` in `.env`

### Issue 4: "Insufficient privileges to complete the operation"
**Solution:**
1. Check if admin consent was granted
2. Verify your account has the necessary permissions
3. May need to ask your organization's Azure admin

### Issue 5: Token doesn't refresh automatically
**Solution:**
1. Ensure `offline_access` scope is being requested
2. Check that `refresh_token` is being saved to database
3. Verify token refresh logic in `main.py`

---

## 🚀 Production Deployment Checklist

When deploying to production:

- [ ] Update `AZURE_REDIRECT_URI` to production URL
- [ ] Add production redirect URI to Azure portal
- [ ] Use environment-specific secrets (Azure Key Vault, AWS Secrets Manager)
- [ ] Enable HTTPS (SSL/TLS)
- [ ] Set `ENVIRONMENT=production` in `.env`
- [ ] Rotate client secrets every 6-12 months
- [ ] Set up monitoring for failed auth attempts
- [ ] Configure proper logging (remove debug prints)
- [ ] Use PostgreSQL instead of SQLite
- [ ] Set shorter token expiration times
- [ ] Enable rate limiting

---

## 📞 Getting Help

### Azure Portal Quick Links
- **Azure Portal**: https://portal.azure.com
- **App Registrations**: https://portal.azure.com/#blade/Microsoft_AAD_IAM/ActiveDirectoryMenuBlade/RegisteredApps
- **Microsoft Graph Explorer**: https://developer.microsoft.com/en-us/graph/graph-explorer

### Documentation
- **Microsoft Graph API Docs**: https://docs.microsoft.com/en-us/graph/
- **MSAL Python Docs**: https://msal-python.readthedocs.io/
- **Azure AD Auth Docs**: https://docs.microsoft.com/en-us/azure/active-directory/develop/

### Testing Tools
- **Microsoft Graph Explorer**: Test Graph API calls with your account
- **jwt.io**: Decode and inspect JWT tokens
- **Postman**: Test OAuth flows manually

---

## ✅ Verification Checklist

Before running the application, verify:

- [ ] Azure AD App Registration created
- [ ] Client ID copied to `.env`
- [ ] Tenant ID copied to `.env`
- [ ] Client Secret generated and copied to `.env`
- [ ] Redirect URI set to `http://localhost:8000/auth/callback`
- [ ] All 4 Graph API permissions added (User.Read, Mail.Read, Mail.ReadWrite, Mail.Send)
- [ ] Admin consent granted (green checkmarks in Azure portal)
- [ ] `MAILBOX_EMAIL` set to your work email in `.env`
- [ ] Backend `.env` file saved
- [ ] Backend server can start without errors
- [ ] Can visit `http://localhost:8000/auth/login` without 500 error
- [ ] Microsoft login page appears when accessing auth endpoint

---

**Next Steps After Setup:**
1. Restart your backend server to load new environment variables
2. Visit http://localhost:5001 in your browser
3. Click "Sign in with Microsoft" button
4. Complete the OAuth flow
5. Start using the CRM application!

**Questions?** Check the troubleshooting section above or review the Azure AD documentation.
