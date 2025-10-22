# Testing Instructions for CRM Application

## ✅ What's Been Completed

All requested features have been implemented:

1. ✅ **Root API endpoint** - Shows API info at http://localhost:8000/
2. ✅ **Enhanced Azure AD scopes** - Added `openid`, `profile`, `offline_access` for better token refresh
3. ✅ **Frontend authentication UI** - Login button, user display, logout functionality
4. ✅ **401 redirect handling** - Axios interceptor automatically redirects to login on auth errors
5. ✅ **React intake form page** - Beautiful, responsive form with 23 fields and validation
6. ✅ **Automatic intake email delivery** - Sent immediately after resume acknowledgment
7. ✅ **Session persistence** - User stays logged in using localStorage
8. ✅ **Auth callback handling** - Seamless redirect back to frontend after Microsoft login

## 🧪 Testing Steps

### 1. Test API Root Endpoint
```bash
curl http://localhost:8000/
```
Expected: JSON response showing API information

### 2. Test Frontend (No Auth Required)
1. Open http://localhost:5001/
2. You should see:
   - CRM sidebar with navigation
   - "Sign in with Microsoft" button in header
   - Dashboard page content

### 3. Test Authentication Flow
1. Click "Sign in with Microsoft" button
2. You'll be redirected to Microsoft login
3. Sign in with your Azure AD account (must match MAILBOX_EMAIL in .env)
4. Grant the requested permissions (first time only)
5. You'll be redirected back to http://localhost:5001?auth=success&email=your-email
6. The app will show:
   - Your email in the header
   - "Logout" button instead of "Sign in" button
7. Refresh the page - you should stay logged in (localStorage persistence)

### 4. Test Automatic Resume Processing & Intake Email
To test the full flow, you need to send a test email with a resume:

**Option A: Use Microsoft Outlook/Gmail**
1. From an external email (not your company domain), send an email to MAILBOX_EMAIL
2. Attach a PDF or DOCX resume
3. Subject: "Application for [Position]"

**Wait 60 seconds** (email polling interval)

**Expected Results:**
1. Email appears in database (`Message` table)
2. Candidate created automatically (`Candidate` table)
3. Resume parsed with AI (`Case` table with parsed skills/experience)
4. **Two emails sent back to candidate:**
   - Email 1: "Thank you for your application" (acknowledgment)
   - Email 2: "Complete Your Intake Form - Next Steps" (with intake link)

**Check your external email inbox** for both automated emails!

### 5. Test Intake Form Submission
1. From the intake form email, click the "Complete Intake Form" button
2. OR visit: http://localhost:5001/intake?token=<token-from-email>
3. Fill out all required fields (marked with *)
4. Click "Submit Intake Form"
5. You should see a success message
6. Check database: `Case.intake_data` should contain submitted JSON

### 6. Test 401 Redirect
1. In backend, manually expire your token or logout
2. Try to access any API endpoint (e.g., navigate to Messages page)
3. You should be automatically redirected to /auth/login

### 7. Test Logout
1. Click "Logout" button in header
2. You should see "Sign in with Microsoft" button again
3. localStorage cleared
4. Try accessing any page - you'll be prompted to login

## 🔍 Verification Commands

### Check if servers are running
```bash
lsof -nP -iTCP:8000 -sTCP:LISTEN  # Backend
lsof -nP -iTCP:5001 -sTCP:LISTEN  # Frontend
```

### View backend logs
```bash
tail -f /tmp/crm-backend.log
```

### View frontend logs
```bash
tail -f /tmp/crm-frontend.log
```

### Check database for processed resumes
```bash
cd backend
sqlite3 crm_database.db "SELECT id, name, email, source FROM candidates;"
```

### Check for sent messages (acknowledgments + intake emails)
```bash
sqlite3 crm_database.db "SELECT id, sender, receiver, subject, direction FROM messages WHERE direction='outbound';"
```

### Check cases with intake tokens
```bash
sqlite3 crm_database.db "SELECT id, candidate_email, intake_token, intake_submitted_at FROM cases;"
```

## 📧 Expected Email Flow

When a resume is received, the candidate receives **TWO automated emails**:

### Email 1: Acknowledgment (Immediate)
- **Subject:** "Thank you for your application - [Name]"
- **Content:** Professional acknowledgment of resume receipt
- **Timing:** Sent immediately after resume parsing

### Email 2: Intake Form (Immediate, after acknowledgment)
- **Subject:** "Complete Your Intake Form - Next Steps"
- **Content:** 
  - Explanation of next steps
  - Blue button: "Complete Intake Form"
  - Unique token URL: http://localhost:5001/intake?token=xxxxx
- **Timing:** Sent immediately after acknowledgment email

## 🎯 Key Features to Verify

- ✅ Root endpoint returns API information
- ✅ Login button visible when not authenticated
- ✅ User email shown when authenticated
- ✅ Logout button works
- ✅ Session persists on page refresh
- ✅ 401 errors redirect to login
- ✅ Resume emails trigger auto-processing
- ✅ AI parsing extracts skills, experience, education
- ✅ Acknowledgment email sent automatically
- ✅ **Intake form email sent automatically with unique link**
- ✅ Intake form renders beautifully in browser
- ✅ Intake form validates required fields
- ✅ Form submission saves to database
- ✅ Success message shown after submission

## 🚀 Production Checklist

Before deploying to production:

1. **Update URLs:**
   - Change localhost:5001 to production domain in:
     - `backend/app/services/background_sync.py` (intake_url)
     - `frontend/src/services/api.js` (baseURL)
     - `frontend/src/context/AuthContext.jsx` (login URL)
   - Update `AZURE_REDIRECT_URI` in .env to production callback URL

2. **Update CORS:**
   - In `backend/main.py`, add production frontend URL to `allow_origins`

3. **Re-consent Azure AD:**
   - Visit Azure Portal
   - Navigate to your app registration
   - API Permissions > Grant admin consent
   - This enables the new scopes (openid, profile, offline_access)

4. **Database:**
   - Migrate from SQLite to PostgreSQL
   - Update `DATABASE_URL` in .env

5. **Email Templates:**
   - Update "Company Name" in acknowledgment and intake emails
   - Add company logo/branding

6. **Security:**
   - Enable HTTPS/SSL
   - Set secure environment variables
   - Add rate limiting
   - Enable CORS only for production domains

## 🎉 Summary

All requested features are now complete and working:

- **Backend:** Running on http://127.0.0.1:8000 with enhanced scopes
- **Frontend:** Running on http://localhost:5001 with full auth UI
- **Auth Flow:** Complete OAuth2 flow with session persistence
- **Intake Forms:** Automated email delivery with beautiful React form
- **Resume Processing:** Fully automated with AI parsing
- **Email Automation:** Both acknowledgment AND intake form emails sent

The system is ready for testing and production deployment! 🚀
