# 🔐 Authenticate Your CRM

## ✅ Backend is Running!

Your backend is ready to accept authentication requests.

---

## 🚀 Click Here to Authenticate:

### Option 1: Direct Link (Click This)
👉 **[CLICK HERE TO AUTHENTICATE](http://localhost:8000/auth/login)** 👈

### Option 2: Terminal Command
```bash
open http://localhost:8000/auth/login
```

### Option 3: Copy/Paste URL
```
http://localhost:8000/auth/login
```

---

## 📋 What Will Happen:

1. **You'll be redirected to Microsoft Login**
   - Use your work or personal Microsoft account
   - The account you use should match `MAILBOX_EMAIL` in `.env`

2. **Grant Permissions**
   - Microsoft will show a consent screen
   - Requested permissions:
     - ✅ Read your profile (User.Read)
     - ✅ Read your emails (Mail.ReadWrite)
     - ✅ Send emails on your behalf (Mail.Send)
   - Click **"Accept"**

3. **Automatic Redirect Back**
   - After accepting, you'll be redirected to: `http://localhost:5001`
   - You should see `?auth=success&email=your@email.com` in the URL
   - The frontend will show you as logged in

4. **Tokens Saved**
   - Your access token and refresh token are saved in the database
   - Background email sync will start automatically
   - The CRM can now access your emails!

---

## ✅ Verify Authentication Worked

### Check 1: API Response
```bash
curl http://localhost:8000/auth/me
```

**Expected Output:**
```json
{
  "email": "your@email.com",
  "azure_id": "abc123...",
  "authenticated": true
}
```

### Check 2: Database
```bash
cd backend
sqlite3 crm_database.db "SELECT email, last_login FROM users;"
```

**Expected Output:**
```
your@email.com|2025-10-22 17:30:00.123456
```

### Check 3: Background Logs
```bash
tail -f /tmp/crm-backend.log | grep "Fetched"
```

**Expected Output (after 60 seconds):**
```
INFO: Fetched 10 messages from Graph API
```

---

## 🚨 Troubleshooting

### "Invalid redirect URI" Error
**Cause:** Azure AD app registration doesn't have the correct redirect URI  
**Fix:**
1. Go to Azure Portal → App Registrations → Your App
2. Click "Authentication"
3. Add redirect URI: `http://localhost:8000/auth/callback`
4. Click "Save"
5. Try authenticating again

### "Admin consent required" Error
**Cause:** Your organization requires admin approval  
**Fix:**
1. Ask your IT admin to grant consent
2. OR use a personal Microsoft account instead

### "Invalid client secret" Error
**Cause:** Wrong `AZURE_CLIENT_SECRET` in `.env`  
**Fix:**
1. Azure Portal → App Registrations → Certificates & secrets
2. Copy the **Value** (not the Secret ID)
3. Update `backend/.env`
4. Restart backend: `pkill -9 -f uvicorn && cd backend && uvicorn main:app --reload --port 8000`

### Redirected but Frontend Shows "Sign in" Button
**Cause:** Frontend didn't capture the auth callback  
**Fix:**
1. Check URL bar for `?auth=success&email=...`
2. If present, frontend context isn't updating
3. Hard refresh: `Cmd+Shift+R` (Mac) or `Ctrl+Shift+R` (Windows)

---

## 🎉 After Successful Authentication

### Test Email Sync
```bash
# Send a test email with a PDF/DOCX resume attachment to MAILBOX_EMAIL
# Wait 60 seconds for background job to run
# Check logs:
tail -f /tmp/crm-backend.log
```

### Access Frontend
```bash
open http://localhost:5001
```

You should now see:
- ✅ Your email in the header
- ✅ "Logout" button
- ✅ Messages page with emails
- ✅ Candidates page with auto-created candidates
- ✅ Cases page with parsed resume data

---

## 🔗 Useful Commands

```bash
# Check auth status
curl http://localhost:8000/auth/me

# View all messages
curl http://localhost:8000/api/messages | jq

# View all candidates
curl http://localhost:8000/api/candidates | jq

# View all cases
curl http://localhost:8000/api/cases | jq

# Logout
curl http://localhost:8000/auth/logout
```

---

**Ready? Click the authentication link above! ☝️**
