# OAuth 2.0 Flow Diagram for CRM Application

## 🔄 Complete Authentication Flow

```
┌─────────────┐                                           ┌──────────────────┐
│   Browser   │                                           │  Azure AD / MS   │
│   (User)    │                                           │  Login Service   │
└──────┬──────┘                                           └────────┬─────────┘
       │                                                            │
       │  1. Click "Sign in with Microsoft"                        │
       │                                                            │
       ▼                                                            │
┌─────────────────┐                                                │
│  React Frontend │                                                │
│ localhost:5001  │                                                │
└────────┬────────┘                                                │
         │                                                          │
         │  2. Redirect to backend auth                            │
         │  GET /auth/login                                        │
         │                                                          │
         ▼                                                          │
┌──────────────────┐                                               │
│  FastAPI Backend │                                               │
│  localhost:8000  │                                               │
└────────┬─────────┘                                               │
         │                                                          │
         │  3. Build OAuth URL with:                               │
         │     - client_id                                         │
         │     - redirect_uri                                      │
         │     - scopes (User.Read, Mail.*, offline_access)        │
         │     - response_type=code                                │
         │                                                          │
         │  4. Redirect to Microsoft                               │
         │  ──────────────────────────────────────────────────────▶│
         │                                                          │
         │                    5. Show Microsoft Login Page         │
         │                       (user enters credentials)         │
         │                                                          │
         │                    6. Show Consent Screen               │
         │                       (grant permissions)               │
         │                                                          │
         │  7. Redirect back with authorization code               │
         │  ◀──────────────────────────────────────────────────────│
         │  http://localhost:8000/auth/callback?code=ABC123...    │
         │                                                          │
         ▼                                                          │
┌──────────────────┐                                               │
│   /auth/callback │                                               │
│   (Backend)      │                                               │
└────────┬─────────┘                                               │
         │                                                          │
         │  8. Exchange code for tokens                            │
         │  POST /oauth2/v2.0/token                                │
         │  ──────────────────────────────────────────────────────▶│
         │                                                          │
         │  9. Return tokens:                                      │
         │     - access_token (valid 1 hour)                       │
         │     - refresh_token (valid weeks/months)                │
         │     - id_token (user info)                              │
         │  ◀──────────────────────────────────────────────────────│
         │                                                          │
         │  10. Save to database:                                  │
         │      - user.access_token                                │
         │      - user.refresh_token                               │
         │      - user.token_expires_at                            │
         │                                                          │
         ▼                                                          │
┌──────────────────┐                                               │
│   SQLite DB      │                                               │
│   users table    │                                               │
└────────┬─────────┘                                               │
         │                                                          │
         │  11. Redirect to frontend with success                  │
         │                                                          │
         ▼                                                          │
┌─────────────────┐                                                │
│  React Frontend │                                                │
│  ?auth=success  │                                                │
│  &email=...     │                                                │
└────────┬────────┘                                                │
         │                                                          │
         │  12. Store user in localStorage                         │
         │  13. Show "Logged in as: user@company.com"              │
         │                                                          │
         ▼                                                          │
    ✅ User is authenticated!
```

---

## 📧 Making Graph API Calls (After Authentication)

```
┌─────────────────┐
│  React Frontend │
│  (any page)     │
└────────┬────────┘
         │
         │  API Request (e.g., GET /api/messages)
         │  with cookies/credentials
         │
         ▼
┌──────────────────┐
│  FastAPI Backend │
│  /api/messages   │
└────────┬─────────┘
         │
         │  1. Get latest user from DB
         │     SELECT * FROM users ORDER BY token_expires_at DESC
         │
         ▼
┌──────────────────┐
│   Check Token    │
│   Expiration     │
└────────┬─────────┘
         │
         │  Is token expired? (token_expires_at < now)
         │
         ├─── NO ──────────────────────────┐
         │                                  │
         │                                  │  Use existing access_token
         │                                  │
         └─── YES ─────┐                   │
                        │                   │
                        ▼                   │
              ┌──────────────────┐         │
              │  Refresh Token   │         │
              │  (MSAL Python)   │         │
              └────────┬─────────┘         │
                       │                    │
                       │  POST to Azure AD  │
                       │  with refresh_token│
                       │                    │
                       ▼                    │
              ┌──────────────────┐         │
              │  Get New Tokens  │         │
              │  - access_token  │         │
              │  - refresh_token │         │
              └────────┬─────────┘         │
                       │                    │
                       │  Update DB         │
                       │                    │
                       └──────────┬─────────┘
                                  │
                                  │  Now have valid access_token
                                  │
                                  ▼
                        ┌─────────────────────┐
                        │  Call Graph API     │
                        │  GET /me/messages   │
                        │  with access_token  │
                        └──────────┬──────────┘
                                   │
                                   ▼
                        ┌──────────────────────┐
                        │  Microsoft Graph API │
                        └──────────┬───────────┘
                                   │
                                   │  Return email data
                                   │
                                   ▼
                        ┌──────────────────────┐
                        │  Process & Return    │
                        │  to Frontend         │
                        └──────────────────────┘
```

---

## 🔄 Token Refresh Flow

```
Access Token Lifespan:
├─ 0 min     │ Token created (valid for 60 min)
├─ 10 min    │ Making API calls ✅
├─ 30 min    │ Making API calls ✅
├─ 59 min    │ Token still valid ✅
├─ 60 min    │ Token expires ❌
│
│  Without refresh_token: User must log in again
│  With refresh_token: Automatic refresh!
│
└─ 61 min    │ Backend detects expiration
              │ Calls: acquire_token_by_refresh_token()
              │ Gets: New access_token (valid 60 min)
              │       New refresh_token (valid weeks)
              │ Continues: API calls work ✅
```

**Why `offline_access` is important:**
- Without it: refresh_token might not be issued
- With it: You get a long-lived refresh_token
- User stays logged in for days/weeks without re-authenticating

---

## 🔐 Token Storage & Security

### In Database (users table):
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email TEXT,
    azure_id TEXT,
    access_token TEXT,           -- Changes every hour
    refresh_token TEXT,          -- Changes when refreshed
    token_expires_at INTEGER,    -- Unix timestamp
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Security Best Practices:
```
✅ DO:
- Store tokens in database (server-side)
- Use HTTPS in production
- Set secure, httpOnly cookies
- Rotate refresh tokens
- Expire sessions after inactivity
- Use environment variables for secrets

❌ DON'T:
- Store tokens in localStorage (frontend)
- Store tokens in cookies accessible by JavaScript
- Commit tokens to git
- Share tokens between users
- Use HTTP in production
- Hard-code client secrets
```

---

## 📊 Permissions & Scopes Mapping

```
┌─────────────────────────────────────────────────────────┐
│  Azure AD Permission → Graph API Scope → What it allows │
└─────────────────────────────────────────────────────────┘

User.Read
  ↓
  Scope: "User.Read"
  ↓
  Allows: GET /me
  Returns: { "mail": "user@company.com", "displayName": "..." }

Mail.Read
  ↓
  Scope: "Mail.Read"
  ↓
  Allows: GET /me/messages
          GET /me/messages/{id}
          GET /me/messages/{id}/attachments
  Returns: Email list, email details, attachments

Mail.ReadWrite
  ↓
  Scope: "Mail.ReadWrite"
  ↓
  Allows: Everything in Mail.Read PLUS:
          PATCH /me/messages/{id} (mark read/unread)
          DELETE /me/messages/{id}
          POST /me/messages/{id}/move

Mail.Send
  ↓
  Scope: "Mail.Send"
  ↓
  Allows: POST /me/sendMail
          POST /me/messages/{id}/reply
          POST /me/messages/{id}/forward
  Returns: 202 Accepted (email sent)

offline_access
  ↓
  Scope: "offline_access"
  ↓
  Allows: Receiving refresh_token in OAuth response
  Effect: User stays logged in longer (no re-auth needed)
```

---

## 🎯 CRM Application Flow Summary

```
1. User visits http://localhost:5001
   ↓
2. Sees "Sign in with Microsoft" button
   ↓
3. Clicks button → redirects to /auth/login
   ↓
4. Backend builds OAuth URL
   ↓
5. Redirects to Microsoft login
   ↓
6. User enters Microsoft credentials
   ↓
7. Microsoft shows consent screen
   ↓
8. User grants permissions
   ↓
9. Redirects to /auth/callback with code
   ↓
10. Backend exchanges code for tokens
    ↓
11. Saves tokens to database
    ↓
12. Redirects to frontend with success
    ↓
13. Frontend stores user info
    ↓
14. ✅ User authenticated!
    ↓
15. Background job starts (every 60s):
    - Fetches emails from Graph API
    - Finds resume attachments
    - Creates candidates
    - Sends acknowledgment emails
    ↓
16. User can:
    - View candidates
    - Read messages
    - Manage cases
    - Send intake forms
```

---

## 🛠️ Debugging Tips

### Check if authenticated:
```bash
# Browser
http://localhost:8000/auth/me

# Terminal
curl http://localhost:8000/auth/me
```

### Check token expiration:
```bash
cd backend
sqlite3 crm_database.db "
  SELECT 
    email, 
    datetime(token_expires_at, 'unixepoch') as expires_at,
    CASE 
      WHEN token_expires_at > strftime('%s', 'now') 
      THEN 'Valid ✅' 
      ELSE 'Expired ❌' 
    END as status
  FROM users;
"
```

### Test Graph API directly:
```bash
# Get access token from DB
TOKEN=$(cd backend && sqlite3 crm_database.db "SELECT access_token FROM users LIMIT 1;")

# Test API call
curl -H "Authorization: Bearer $TOKEN" \
  https://graph.microsoft.com/v1.0/me
```

### Force token refresh:
```bash
# Set expiration to past
cd backend
sqlite3 crm_database.db "
  UPDATE users 
  SET token_expires_at = strftime('%s', 'now') - 3600;
"

# Next API call will trigger refresh
```

---

## 📚 Related Files in This Project

- **Backend Auth**: `backend/app/routes/auth.py`
- **Token Management**: `backend/main.py` (get_access_token_from_db)
- **Graph Service**: `backend/app/services/graph_service.py`
- **Frontend Auth**: `frontend/src/context/AuthContext.jsx`
- **Environment Config**: `backend/.env`
- **Setup Guide**: `AZURE_SETUP_GUIDE.md`
- **API Reference**: `GRAPH_API_REFERENCE.md`
