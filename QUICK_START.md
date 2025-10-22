# 🚀 Quick Start Checklist

## What You Need to Do Next

Follow these steps in order to get your CRM application running:

---

## ✅ Step 1: Azure AD App Registration (15 minutes)

**Read:** [AZURE_SETUP_GUIDE.md](AZURE_SETUP_GUIDE.md)

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to **Azure Active Directory** → **App registrations**
3. Click **"+ New registration"**
4. Fill in:
   - Name: `CRM Application`
   - Redirect URI: `http://localhost:8000/auth/callback`
5. Click **Register**

**Copy these values immediately:**
```
Application (client) ID: ________________________
Directory (tenant) ID: ________________________
```

---

## ✅ Step 2: Create Client Secret (2 minutes)

1. In your app, go to **Certificates & secrets**
2. Click **"+ New client secret"**
3. Description: `CRM App Secret`
4. Expires: 24 months
5. Click **Add**

**⚠️ COPY THIS NOW (you can't see it again):**
```
Client Secret Value: ________________________
```

---

## ✅ Step 3: Add API Permissions (5 minutes)

1. Go to **API permissions**
2. Click **"+ Add a permission"** → **Microsoft Graph** → **Delegated permissions**
3. Add these permissions:
   - ✅ `User.Read`
   - ✅ `Mail.Read`
   - ✅ `Mail.ReadWrite`
   - ✅ `Mail.Send`
4. Click **"Grant admin consent for [Your Organization]"**
5. Verify all have green checkmarks ✅

---

## ✅ Step 4: Configure .env File (3 minutes)

1. Open `backend/.env` in your text editor
2. Fill in the values you copied:

```bash
# Replace with YOUR values from Azure portal
AZURE_CLIENT_ID=paste-your-client-id-here
AZURE_TENANT_ID=paste-your-tenant-id-here
AZURE_CLIENT_SECRET=paste-your-client-secret-here
AZURE_REDIRECT_URI=http://localhost:8000/auth/callback

# Replace with YOUR work email
MAILBOX_EMAIL=your.email@yourcompany.com

# Keep these as-is
INBOX_SYNC_INTERVAL=60
DATABASE_URL=sqlite+aiosqlite:///./crm_database.db

# Optional: Add AI keys if you have them
GROQ_API_KEY=your-groq-key-if-you-have-one
OPENAI_API_KEY=your-openai-key-if-you-have-one
```

3. Save the file

---

## ✅ Step 5: Start the Application (2 minutes)

### Option A: Automatic (Recommended)
```bash
chmod +x start_crm.sh
./start_crm.sh
```

### Option B: Manual
```bash
# Terminal 1 - Backend
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn main:app --reload --port 8000

# Terminal 2 - Frontend
cd frontend
npm install
npm run dev
```

---

## ✅ Step 6: Test Authentication (2 minutes)

1. Open browser: http://localhost:5001
2. You should see the CRM dashboard with **"Sign in with Microsoft"** button
3. Click **"Sign in with Microsoft"**
4. You'll be redirected to Microsoft login
5. Enter your work email and password
6. Grant permissions when prompted
7. You'll be redirected back to http://localhost:5001
8. You should see **"Logged in as: your.email@company.com"**

✅ **SUCCESS!** You're authenticated!

---

## ✅ Step 7: Test Email Sync (5 minutes)

### Send a Test Email
1. From an external email (Gmail, personal email, etc.)
2. Send an email to: `your.email@yourcompany.com` (the MAILBOX_EMAIL you configured)
3. Subject: `Test Application - Software Engineer`
4. Body: `Please find my resume attached`
5. Attach a PDF or DOCX file (can be any PDF, doesn't have to be a real resume)

### Wait for Sync (60 seconds)
The background job runs every 60 seconds.

### Check Results
```bash
# Check backend logs
tail -f /tmp/crm-backend.log

# Or check database
cd backend
sqlite3 crm_database.db "SELECT * FROM candidates;"
sqlite3 crm_database.db "SELECT * FROM messages;"
```

### Verify in Frontend
1. Go to http://localhost:5001/candidates
2. You should see the new candidate created
3. Go to http://localhost:5001/messages
4. You should see the email message

---

## 🎯 What Should Be Working Now

### ✅ Authentication
- [x] "Sign in with Microsoft" button visible
- [x] Can log in with Microsoft account
- [x] User email displayed in header
- [x] Can log out

### ✅ Email Sync
- [x] Emails fetched from your inbox every 60 seconds
- [x] Resume emails detected (PDF/DOCX attachments)
- [x] Candidates auto-created from external emails
- [x] Messages stored in database

### ✅ Frontend Pages
- [x] Dashboard shows overview
- [x] Candidates page lists all candidates
- [x] Messages page lists all emails
- [x] Cases page shows recruitment cases
- [x] Intake form page (access via token URL)

### ✅ API Endpoints
- [x] GET /auth/me - Returns current user
- [x] GET /api/candidates - Lists candidates
- [x] GET /api/messages - Lists messages
- [x] GET /api/cases - Lists cases
- [x] POST /api/intake/send - Generates intake form
- [x] GET /api/intake/form?token=X - Displays intake form

---

## 🐛 Troubleshooting

### Problem: "Internal Server Error" when clicking "Sign in"
**Solution:**
1. Check that all 4 values in `.env` are filled in correctly
2. Verify the values match what's in Azure portal
3. Restart backend: `pkill -f uvicorn && cd backend && uvicorn main:app --reload`

### Problem: "AADSTS65001: User has not consented"
**Solution:**
1. Go to Azure portal → Your app → API permissions
2. Click "Grant admin consent for [Organization]"
3. Try logging in again

### Problem: "redirect_uri_mismatch"
**Solution:**
1. Check Azure portal → Authentication → Redirect URIs
2. Must be exactly: `http://localhost:8000/auth/callback`
3. Check `.env` has: `AZURE_REDIRECT_URI=http://localhost:8000/auth/callback`

### Problem: Emails not syncing
**Solution:**
1. Make sure you're logged in (visit /auth/login)
2. Check `MAILBOX_EMAIL` matches the account you logged in with
3. Wait 60 seconds for next sync
4. Check logs: `tail -f /tmp/crm-backend.log`

### Problem: Frontend shows 404
**Solution:**
1. Make sure Vite dev server is running on port 5001
2. Check: `lsof -i:5001`
3. If not running: `cd frontend && npm run dev`

---

## 📊 Verification Commands

### Check if servers are running:
```bash
# Backend (should show uvicorn process)
ps aux | grep uvicorn | grep -v grep

# Frontend (should show Vite process)
ps aux | grep vite | grep -v grep
```

### Check if authenticated:
```bash
curl http://localhost:8000/auth/me
# Should return: {"email": "...", "authenticated": true}
```

### Check database:
```bash
cd backend
sqlite3 crm_database.db "SELECT COUNT(*) FROM users;"
sqlite3 crm_database.db "SELECT COUNT(*) FROM candidates;"
sqlite3 crm_database.db "SELECT COUNT(*) FROM messages;"
```

### Test Graph API access:
```bash
# Get your access token
TOKEN=$(cd backend && sqlite3 crm_database.db "SELECT access_token FROM users LIMIT 1;")

# Test API call
curl -H "Authorization: Bearer $TOKEN" \
  https://graph.microsoft.com/v1.0/me
```

---

## 📚 Need More Help?

### Documentation
- **Azure Setup**: [AZURE_SETUP_GUIDE.md](AZURE_SETUP_GUIDE.md)
- **Graph API**: [GRAPH_API_REFERENCE.md](GRAPH_API_REFERENCE.md)
- **OAuth Flow**: [OAUTH_FLOW_DIAGRAM.md](OAUTH_FLOW_DIAGRAM.md)
- **Main README**: [README.md](README.md)

### Testing
- **Test Instructions**: [TEST_INSTRUCTIONS.md](TEST_INSTRUCTIONS.md)

### Quick Links
- **Azure Portal**: https://portal.azure.com
- **Graph Explorer**: https://developer.microsoft.com/en-us/graph/graph-explorer
- **API Docs**: http://localhost:8000/docs (when backend is running)

---

## 🎉 Success Indicators

You'll know everything is working when:

1. ✅ You can log in with Microsoft account
2. ✅ You see your email in the header: "Logged in as: you@company.com"
3. ✅ Backend logs show: `INFO: Polling inbox for new emails...`
4. ✅ Test email creates a candidate in the database
5. ✅ You can see candidates at http://localhost:5001/candidates
6. ✅ You can see messages at http://localhost:5001/messages
7. ✅ No errors in browser console (F12)
8. ✅ No errors in backend logs (`tail -f /tmp/crm-backend.log`)

---

**Estimated Total Setup Time: 25-30 minutes**

**Current Status:** 
- ✅ Backend code complete
- ✅ Frontend code complete
- ✅ Database migrations ready
- ⏳ **Waiting for Azure AD setup** (you need to do this)
- ⏳ **Waiting for .env configuration** (you need to do this)

**Next Action:** Start with Step 1 above! 🚀
