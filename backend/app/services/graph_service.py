import httpx

GRAPH_API_BASE = "https://graph.microsoft.com/v1.0"

class GraphAPIError(Exception):
    pass

async def _auth_headers(access_token: str) -> dict:
    return {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}

async def fetch_emails_from_graph(access_token: str, limit: int = 50) -> list[dict]:
    url = f"{GRAPH_API_BASE}/me/messages?$top={limit}&$orderby=receivedDateTime desc&$expand=attachments"
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(url, headers=await _auth_headers(access_token))
        if resp.status_code == 401:
            raise GraphAPIError("Unauthorized - token expired or invalid")
        if resp.status_code >= 400:
            raise GraphAPIError(f"Graph error {resp.status_code}: {resp.text}")
        data = resp.json()
        items = []
        for m in data.get('value', []):
            items.append({
                'id': m.get('id'),
                'subject': m.get('subject'),
                'from': (m.get('from') or {}).get('emailAddress'),
                'to': [r.get('emailAddress') for r in (m.get('toRecipients') or [])],
                'receivedDateTime': m.get('receivedDateTime'),
                'body': (m.get('body') or {}).get('content'),
                'attachments': m.get('attachments') or [],
            })
        return items

async def send_email_via_graph(access_token: str, to_email: str, subject: str, body: str) -> None:
    url = f"{GRAPH_API_BASE}/me/sendMail"
    payload = {
        "message": {
            "subject": subject,
            "body": {"contentType": "HTML", "content": body},
            "toRecipients": [{"emailAddress": {"address": to_email}}],
        },
        "saveToSentItems": True,
    }
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(url, headers=await _auth_headers(access_token), json=payload)
        if resp.status_code == 401:
            raise GraphAPIError("Unauthorized - token expired or invalid")
        if resp.status_code >= 400:
            raise GraphAPIError(f"Graph error {resp.status_code}: {resp.text}")

async def get_user_info(access_token: str) -> dict:
    url = f"{GRAPH_API_BASE}/me"
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(url, headers=await _auth_headers(access_token))
        if resp.status_code == 401:
            raise GraphAPIError("Unauthorized - token expired or invalid")
        if resp.status_code >= 400:
            raise GraphAPIError(f"Graph error {resp.status_code}: {resp.text}")
        d = resp.json()
        return {"email": d.get('mail') or d.get('userPrincipalName'), "displayName": d.get('displayName'), "id": d.get('id')}
