# Authentication Flow for CRM

## 🔑 Why Authentication is Required

The CRM application needs authentication because it:
- **Reads your emails** from Microsoft 365/Outlook inbox
- **Sends emails** on your behalf (acknowledgments, intake forms)
- **Marks emails as read/unread**
- **Downloads email attachments** (resumes)

Without authentication, the application **cannot access your mailbox**.

---

## 🔄 Complete Authentication Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    1. USER VISITS FRONTEND                       │
│                   http://localhost:5001                          │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│              2. USER NOT AUTHENTICATED                           │
│        Frontend shows "Sign in with Microsoft" button            │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ User clicks button
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│           3. REDIRECT TO BACKEND AUTH ENDPOINT                   │
│              GET http://localhost:8000/auth/login                │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│         4. BACKEND REDIRECTS TO MICROSOFT LOGIN                  │
│      https://login.microsoftonline.com/{tenant}/oauth2/...       │
│                                                                   │
│      Requested Permissions:                                      │
│      • User.Read (view profile)                                  │
│      • Mail.ReadWrite (read/modify emails)                       │
│      • Mail.Send (send emails)                                   │
│      • offline_access (refresh token)                            │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│              5. USER ENTERS MICROSOFT CREDENTIALS                │
│                  (work or personal account)                      │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│               6. USER GRANTS PERMISSIONS                         │
│     Microsoft shows consent screen with requested permissions    │
│                 User clicks "Accept"                             │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│          7. MICROSOFT REDIRECTS TO CALLBACK URL                  │
│      GET http://localhost:8000/auth/callback?code=ABC123...      │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│         8. BACKEND EXCHANGES CODE FOR TOKENS                     │
│                                                                   │
│   Backend receives:                                              │
│   • Authorization code                                           │
│                                                                   │
│   Backend sends to Microsoft:                                    │
│   • Client ID + Secret                                           │
│   • Authorization code                                           │
│                                                                   │
│   Microsoft returns:                                             │
│   • access_token (valid ~1 hour)                                 │
│   • refresh_token (valid ~90 days)                               │
│   • id_token (user info: email, name)                            │
│   • expires_in (3600 seconds)                                    │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│            9. BACKEND SAVES TOKENS TO DATABASE                   │
│                                                                   │
│   users table:                                                   │
│   • email: user@company.com                                      │
│   • azure_id: unique-azure-id                                    │
│   • access_token: eyJ0eXAi...                                    │
│   • refresh_token: 0.AXEA...                                     │
│   • token_expires_at: 1729612345                                 │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│         10. BACKEND REDIRECTS TO FRONTEND                        │
│   http://localhost:5001?auth=success&email=user@company.com      │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│            11. FRONTEND SHOWS USER AS LOGGED IN                  │
│                                                                   │
│   • Header shows user email                                      │
│   • "Logout" button visible                                      │
│   • User info stored in localStorage                             │
│   • All API calls now work (messages, candidates, cases)         │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📧 Background Email Sync (After Authentication)

Once authenticated, the **background job** runs automatically:

```
┌─────────────────────────────────────────────────────────────────┐
│          BACKGROUND JOB (every 60 seconds)                       │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│    1. Job fetches latest access token from database             │
│       • Checks if token is expired (token_expires_at)            │
│       • If expired, uses refresh_token to get new access_token   │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│    2. Job calls Microsoft Graph API                              │
│       GET https://graph.microsoft.com/v1.0/me/messages           │
│       Authorization: Bearer {access_token}                       │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│    3. Filters emails for resumes                                 │
│       • Has PDF/DOCX attachment                                  │
│       • From external sender                                     │
│       • Sent to MAILBOX_EMAIL                                    │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│    4. Creates candidate + parses resume                          │
│       • Extracts text from PDF/DOCX                              │
│       • Sends to AI for parsing (name, skills, etc.)             │
│       • Saves to database                                        │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│    5. Sends acknowledgment email                                 │
│       POST https://graph.microsoft.com/v1.0/me/sendMail          │
│       • "Thank you for your resume..." email                     │
│       • Includes intake form link                                │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔒 Token Lifecycle

### Access Token
- **Lifetime**: ~60 minutes
- **Purpose**: Used for all Graph API calls
- **When expired**: Automatically refreshed using refresh token

### Refresh Token
- **Lifetime**: ~90 days (or until revoked)
- **Purpose**: Get new access tokens without re-authenticating
- **Storage**: Encrypted in database (users.refresh_token)

### Auto-Refresh Logic
```python
# In main.py - get_access_token_from_db()

1. Fetch user from database
2. Check if token_expires_at > current_time + 60 seconds
3. If valid → return access_token
4. If expired:
   - Use MSAL acquire_token_by_refresh_token()
   - Update access_token, refresh_token, token_expires_at
   - Return new access_token
```

---

## 🚫 What Happens Without Authentication

### Frontend
- ❌ Cannot fetch messages from `/api/messages`
- ❌ Cannot see candidates from `/api/candidates`
- ❌ Cannot view cases from `/api/cases`
- ✅ Can still see login page and public routes

### Backend
- ❌ Background email sync **cannot run** (no token = no Graph API access)
- ❌ All protected endpoints return 401 Unauthorized
- ❌ No emails fetched, no candidates created
- ✅ Auth endpoints (`/auth/login`) still work

---

## 🧪 Testing Authentication

### Step 1: Check Current Auth Status
```bash
# Test if anyone is authenticated
curl http://localhost:8000/auth/me

# Expected responses:
# ✅ Authenticated: {"email": "user@company.com", "azure_id": "...", "authenticated": true}
# ❌ Not authenticated: {"detail": "Not authenticated"}
```

### Step 2: Authenticate
```bash
# Option A: Click "Sign in with Microsoft" in frontend
open http://localhost:5001

# Option B: Direct backend login
open http://localhost:8000/auth/login
```

### Step 3: Verify Token Storage
```bash
# Check database for stored tokens
cd backend
sqlite3 crm_database.db "SELECT email, token_expires_at FROM users;"

# Expected output:
# user@company.com|1729615234
```

### Step 4: Test Graph API Access
```bash
# Backend logs should show successful email fetches
tail -f /tmp/crm-backend.log | grep "Fetched.*messages"

# Expected output:
# Fetched 10 messages from Graph API
```

---

## ⚙️ Configuration Required

### Azure AD App Registration
You need these values in `backend/.env`:

```bash
AZURE_CLIENT_ID=abc123...           # From Azure Portal
AZURE_TENANT_ID=xyz789...           # From Azure Portal
AZURE_CLIENT_SECRET=secret...       # Created in Azure Portal
AZURE_REDIRECT_URI=http://localhost:8000/auth/callback
MAILBOX_EMAIL=recruiter@company.com # The mailbox to monitor
```

### Where to Get These Values
See **[AZURE_SETUP_GUIDE.md](AZURE_SETUP_GUIDE.md)** for complete instructions.

---

## 🔧 Troubleshooting

### "Not authenticated" error
**Cause**: No user has logged in yet  
**Solution**: Visit http://localhost:8000/auth/login

### "Token expired" error
**Cause**: Access token expired and refresh failed  
**Solution**: Re-authenticate at /auth/login

### Background sync not working
**Cause**: No valid token in database  
**Solution**: 
1. Authenticate at /auth/login
2. Check logs: `tail -f /tmp/crm-backend.log`
3. Verify MAILBOX_EMAIL matches authenticated account

### "Invalid client secret" error
**Cause**: Wrong AZURE_CLIENT_SECRET in .env  
**Solution**: 
1. Go to Azure Portal → App Registration → Certificates & secrets
2. Copy the **Value** (not Secret ID)
3. Update backend/.env

---

## 📱 Production Considerations

### Session Management
- Currently: Tokens stored in SQLite database
- Production: Use Redis/PostgreSQL for token storage
- Add session timeout logic
- Implement "Remember me" functionality

### Security
- Never log access tokens or refresh tokens
- Use HTTPS in production (required by Microsoft)
- Rotate client secrets regularly (every 6-12 months)
- Monitor token usage and revoke suspicious sessions

### Multi-User Support
- Current: Single user (whoever logs in last)
- Production: Associate tokens with specific users
- Implement user roles (admin, recruiter, viewer)
- Add user management UI

---

## ✅ Quick Checklist

Before the CRM can access emails:

- [ ] Azure AD app registered with correct permissions
- [ ] `backend/.env` configured with Azure credentials
- [ ] Backend server running on port 8000
- [ ] Frontend server running on port 5001
- [ ] User authenticated via `/auth/login`
- [ ] Access token stored in database
- [ ] `MAILBOX_EMAIL` matches authenticated account
- [ ] Background job running (check logs)

Once all checked, the CRM will:
- ✅ Fetch emails every 60 seconds
- ✅ Auto-create candidates from resume emails
- ✅ Send acknowledgment emails
- ✅ Allow viewing messages/candidates/cases in frontend
