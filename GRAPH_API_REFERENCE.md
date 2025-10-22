# Microsoft Graph API Quick Reference

## 🔑 Authentication Headers

All Graph API calls require an access token:

```python
headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}
```

---

## 📧 Email Operations

### 1. List Messages (Inbox Sync)
```python
# GET all messages
GET https://graph.microsoft.com/v1.0/me/messages

# GET with filters
GET https://graph.microsoft.com/v1.0/me/messages?$filter=isRead eq false
GET https://graph.microsoft.com/v1.0/me/messages?$filter=hasAttachments eq true

# GET with expand (include attachments inline)
GET https://graph.microsoft.com/v1.0/me/messages?$expand=attachments

# GET with select (specific fields only)
GET https://graph.microsoft.com/v1.0/me/messages?$select=subject,from,receivedDateTime

# Pagination
GET https://graph.microsoft.com/v1.0/me/messages?$top=50&$skip=0
```

**Response:**
```json
{
  "value": [
    {
      "id": "AAMkAGI...",
      "subject": "Job Application - Software Engineer",
      "from": {
        "emailAddress": {
          "name": "John Doe",
          "address": "john@example.com"
        }
      },
      "receivedDateTime": "2025-10-22T10:30:00Z",
      "hasAttachments": true,
      "body": {
        "contentType": "html",
        "content": "<html>...</html>"
      }
    }
  ]
}
```

### 2. Get Single Message
```python
GET https://graph.microsoft.com/v1.0/me/messages/{message-id}
GET https://graph.microsoft.com/v1.0/me/messages/{message-id}?$expand=attachments
```

### 3. Get Attachments
```python
# List all attachments for a message
GET https://graph.microsoft.com/v1.0/me/messages/{message-id}/attachments

# Get specific attachment
GET https://graph.microsoft.com/v1.0/me/messages/{message-id}/attachments/{attachment-id}
```

**Response:**
```json
{
  "value": [
    {
      "@odata.type": "#microsoft.graph.fileAttachment",
      "id": "AAMkAGI...",
      "name": "resume.pdf",
      "contentType": "application/pdf",
      "size": 245890,
      "isInline": false,
      "contentBytes": "base64-encoded-content-here..."
    }
  ]
}
```

### 4. Send Email
```python
POST https://graph.microsoft.com/v1.0/me/sendMail

# Request Body:
{
  "message": {
    "subject": "Thank you for your application",
    "body": {
      "contentType": "HTML",
      "content": "<h1>Hello!</h1><p>We received your resume.</p>"
    },
    "toRecipients": [
      {
        "emailAddress": {
          "address": "candidate@example.com",
          "name": "Jane Smith"
        }
      }
    ],
    "ccRecipients": [],
    "bccRecipients": []
  },
  "saveToSentItems": true
}
```

**Response:** `202 Accepted` (no body)

### 5. Reply to Message
```python
POST https://graph.microsoft.com/v1.0/me/messages/{message-id}/reply

# Request Body:
{
  "comment": "Thank you for reaching out!",
  "message": {
    "toRecipients": [
      {
        "emailAddress": {
          "address": "candidate@example.com"
        }
      }
    ]
  }
}
```

### 6. Mark as Read/Unread
```python
PATCH https://graph.microsoft.com/v1.0/me/messages/{message-id}

# Request Body:
{
  "isRead": true
}
```

### 7. Delete Message
```python
DELETE https://graph.microsoft.com/v1.0/me/messages/{message-id}
```

---

## 👤 User Operations

### 1. Get Current User Profile
```python
GET https://graph.microsoft.com/v1.0/me

# Response:
{
  "id": "12345678-90ab-cdef-1234-567890abcdef",
  "displayName": "John Doe",
  "mail": "john.doe@company.com",
  "userPrincipalName": "john.doe@company.com",
  "jobTitle": "Recruiter",
  "officeLocation": "New York"
}
```

### 2. Get User's Email Address
```python
GET https://graph.microsoft.com/v1.0/me?$select=mail,userPrincipalName

# Response:
{
  "mail": "john.doe@company.com",
  "userPrincipalName": "john.doe@company.com"
}
```

---

## 📁 Attachment Handling

### Decode Base64 Content
```python
import base64

# Attachment from Graph API
attachment_data = message_attachment['contentBytes']

# Decode from base64
file_content = base64.b64decode(attachment_data)

# Save to file
with open('resume.pdf', 'wb') as f:
    f.write(file_content)
```

### Check Attachment Type
```python
# PDF
if attachment['contentType'] == 'application/pdf':
    # Process PDF

# Word Document
if attachment['contentType'] in [
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/msword'
]:
    # Process DOCX/DOC

# Skip inline images
if attachment.get('isInline', False):
    continue  # Skip inline attachments
```

---

## 🔍 Query Parameters

### $filter (Filter Results)
```python
# Unread messages only
?$filter=isRead eq false

# Messages with attachments
?$filter=hasAttachments eq true

# Messages from specific sender
?$filter=from/emailAddress/address eq 'sender@example.com'

# Messages received after date
?$filter=receivedDateTime ge 2025-10-01T00:00:00Z

# Combine filters with 'and'
?$filter=isRead eq false and hasAttachments eq true
```

### $select (Choose Fields)
```python
# Only get specific fields
?$select=subject,from,receivedDateTime

# Reduces response size and improves performance
```

### $expand (Include Related Data)
```python
# Include attachments in message response
?$expand=attachments

# Include multiple expansions
?$expand=attachments,singleValueExtendedProperties
```

### $top (Limit Results)
```python
# Get first 50 messages
?$top=50

# Maximum: 999 messages per request
```

### $skip (Pagination)
```python
# Skip first 50 results (for page 2)
?$top=50&$skip=50

# Page 3
?$top=50&$skip=100
```

### $orderby (Sort Results)
```python
# Sort by received date (newest first)
?$orderby=receivedDateTime desc

# Sort by subject
?$orderby=subject asc
```

### Combining Parameters
```python
# Complex query example
GET https://graph.microsoft.com/v1.0/me/messages?
  $filter=hasAttachments eq true and isRead eq false
  &$select=subject,from,receivedDateTime,hasAttachments
  &$expand=attachments
  &$orderby=receivedDateTime desc
  &$top=25
```

---

## 🛠️ Python Implementation Examples

### Example 1: Fetch Recent Emails with Attachments
```python
import httpx

async def fetch_emails_with_attachments(access_token: str):
    url = "https://graph.microsoft.com/v1.0/me/messages"
    params = {
        "$filter": "hasAttachments eq true",
        "$expand": "attachments",
        "$orderby": "receivedDateTime desc",
        "$top": 50,
        "$select": "id,subject,from,receivedDateTime,hasAttachments,body"
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
```

### Example 2: Send HTML Email
```python
async def send_acknowledgment_email(access_token: str, to_email: str, candidate_name: str):
    url = "https://graph.microsoft.com/v1.0/me/sendMail"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "message": {
            "subject": "Application Received - Thank You!",
            "body": {
                "contentType": "HTML",
                "content": f"""
                    <html>
                    <body style="font-family: Arial, sans-serif;">
                        <h2>Dear {candidate_name},</h2>
                        <p>Thank you for submitting your application!</p>
                        <p>We have received your resume and will review it shortly.</p>
                        <p>Best regards,<br>HR Team</p>
                    </body>
                    </html>
                """
            },
            "toRecipients": [
                {
                    "emailAddress": {
                        "address": to_email,
                        "name": candidate_name
                    }
                }
            ]
        },
        "saveToSentItems": True
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.status_code == 202
```

### Example 3: Download Attachment
```python
import base64

async def download_attachment(access_token: str, message_id: str, attachment_id: str):
    url = f"https://graph.microsoft.com/v1.0/me/messages/{message_id}/attachments/{attachment_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        attachment = response.json()
        
        # Decode base64 content
        file_content = base64.b64decode(attachment['contentBytes'])
        filename = attachment['name']
        
        # Save to file
        with open(filename, 'wb') as f:
            f.write(file_content)
        
        return filename
```

---

## ⚡ Rate Limits & Best Practices

### Rate Limits
- **Concurrent requests**: 5 requests per user per app
- **Request frequency**: 10,000 requests per 10 minutes per user
- **Batch requests**: Up to 20 individual requests per batch

### Best Practices
1. **Use $select**: Only request fields you need
2. **Use $filter**: Filter on server-side, not client-side
3. **Use $expand wisely**: Only expand when necessary (increases response size)
4. **Implement retry logic**: Handle 429 (Too Many Requests) errors
5. **Cache tokens**: Don't request new tokens for every API call
6. **Use batch requests**: Combine multiple operations when possible

### Error Handling
```python
async def make_graph_request(url: str, headers: dict):
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            # Token expired - refresh and retry
            pass
        elif e.response.status_code == 429:
            # Rate limited - wait and retry
            retry_after = int(e.response.headers.get('Retry-After', 60))
            await asyncio.sleep(retry_after)
            # Retry request
        elif e.response.status_code == 403:
            # Insufficient permissions
            raise Exception("Missing required Graph API permissions")
        else:
            raise
```

---

## 📖 Additional Resources

- **Graph API Explorer**: https://developer.microsoft.com/en-us/graph/graph-explorer
- **API Documentation**: https://docs.microsoft.com/en-us/graph/api/overview
- **Query Parameters**: https://docs.microsoft.com/en-us/graph/query-parameters
- **Error Codes**: https://docs.microsoft.com/en-us/graph/errors
- **Best Practices**: https://docs.microsoft.com/en-us/graph/best-practices-concept

---

## 🎯 Our CRM Application Usage

### In `graph_service.py`:
```python
# Fetch emails every 60 seconds
fetch_emails_from_graph(access_token)
→ GET /me/messages?$expand=attachments&$orderby=receivedDateTime desc

# Send acknowledgment
send_email_via_graph(access_token, to_email, subject, html_body)
→ POST /me/sendMail

# Send intake form link
send_email_via_graph(access_token, candidate_email, "Complete Intake Form", html_with_link)
→ POST /me/sendMail

# Get user info
get_user_info(access_token)
→ GET /me
```

### Permissions Required:
- ✅ `User.Read` - Get user profile
- ✅ `Mail.Read` - Read inbox messages
- ✅ `Mail.ReadWrite` - Mark messages as read
- ✅ `Mail.Send` - Send acknowledgment emails
- ✅ `offline_access` - Refresh tokens (automatic)
