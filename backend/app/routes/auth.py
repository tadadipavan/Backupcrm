from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
from ..database import get_db
from ..config import settings
from ..models.models import User
import msal
import time

router = APIRouter(prefix="/auth", tags=["auth"]) 

# Note: openid, profile, offline_access are implicit and should not be in scopes list
SCOPES = ["User.Read", "Mail.ReadWrite", "Mail.Send"]

@router.get("/login")
async def login(request: Request):
    if not (settings.AZURE_CLIENT_ID and settings.AZURE_TENANT_ID and settings.AZURE_CLIENT_SECRET and settings.AZURE_REDIRECT_URI):
        raise HTTPException(status_code=500, detail="Azure AD env vars not configured")
    
    # Build authorization URL manually to avoid MSAL scope decoration issues
    # MSAL ConfidentialClientApplication adds implicit scopes which can cause errors
    from urllib.parse import urlencode
    import secrets
    
    state = secrets.token_urlsafe(16)
    scope_string = " ".join(SCOPES + ["offline_access"])
    
    params = {
        "client_id": settings.AZURE_CLIENT_ID,
        "response_type": "code",
        "redirect_uri": settings.AZURE_REDIRECT_URI,
        "scope": scope_string,
        "state": state,
        "response_mode": "query"
    }
    
    auth_url = f"https://login.microsoftonline.com/{settings.AZURE_TENANT_ID}/oauth2/v2.0/authorize?{urlencode(params)}"
    return RedirectResponse(url=auth_url)

@router.get("/callback")
async def callback(request: Request, db: AsyncSession = Depends(get_db)):
    params = dict(request.query_params)
    code = params.get("code")
    if not code:
        raise HTTPException(status_code=400, detail="Missing auth code")
    auth_app = msal.ConfidentialClientApplication(
        client_id=settings.AZURE_CLIENT_ID,
        client_credential=settings.AZURE_CLIENT_SECRET,
        authority=f"https://login.microsoftonline.com/{settings.AZURE_TENANT_ID}",
    )
    result = auth_app.acquire_token_by_authorization_code(
        code, 
        scopes=SCOPES, 
        redirect_uri=settings.AZURE_REDIRECT_URI
    )
    if "access_token" not in result:
        raise HTTPException(status_code=400, detail=str(result.get("error_description")))
    email = result.get("id_token_claims", {}).get("preferred_username")
    if not email:
        email = result.get("id_token_claims", {}).get("upn")
    azure_id = result.get("id_token_claims", {}).get("oid")

    # upsert user
    existing = await db.execute(select(User).where(User.email == email))
    user = existing.scalar_one_or_none()
    
    # Calculate token expiration as datetime object
    from datetime import timedelta
    expires_in_seconds = int(result.get("expires_in", 3600))
    expires_at = datetime.now() + timedelta(seconds=expires_in_seconds)
    now = datetime.now()
    
    # Get name from token claims
    name = result.get("id_token_claims", {}).get("name")
    
    if not user:
        user = User(
            email=email,
            name=name,
            azure_id=azure_id, 
            access_token=result["access_token"], 
            refresh_token=result.get("refresh_token"), 
            token_expires_at=expires_at,
            last_login=now
        )
        db.add(user)
    else:
        user.name = name or user.name  # Update name if provided
        user.access_token = result["access_token"]
        user.refresh_token = result.get("refresh_token")
        user.token_expires_at = expires_at
        user.last_login = now
    await db.commit()
    # Redirect to frontend with user info
    return RedirectResponse(url=f"http://localhost:5001?auth=success&email={email}")

@router.get("/logout")
async def logout():
    return {"status": "logged_out"}

@router.get("/me")
async def get_current_user(db: AsyncSession = Depends(get_db)):
    """Get current authenticated user info"""
    # Get the most recent user with valid token
    result = await db.execute(
        select(User).order_by(User.token_expires_at.desc()).limit(1)
    )
    user = result.scalar_one_or_none()
    if not user or not user.access_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # Check if token is still valid
    now = datetime.now()
    if user.token_expires_at and user.token_expires_at < now:
        raise HTTPException(status_code=401, detail="Token expired")
    
    return {
        "email": user.email,
        "name": user.name,
        "azure_id": user.azure_id,
        "authenticated": True
    }
