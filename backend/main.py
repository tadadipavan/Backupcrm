import asyncio
import time
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from app.routes import messages, candidates, cases, auth
from app.config import settings
from app.database import engine, Base, AsyncSessionLocal
from app.models.models import User
from jobs.email_polling_job import start_scheduler
import msal
from app.routes import intake

app = FastAPI(title="CRM Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5002", "http://127.0.0.1:5002"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(messages.router)
app.include_router(candidates.router)
app.include_router(cases.router)
app.include_router(intake.router)

@app.get("/")
async def root():
    """Root endpoint showing API information"""
    return {
        "name": "FastAPI CRM API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "auth": "/auth/login",
            "api": "/api/*",
            "intake": "/api/intake/*"
        }
    }

# Note: openid, profile, offline_access are implicit and should not be in scopes list for MSAL
SCOPES = ["User.Read", "Mail.ReadWrite", "Mail.Send"]

async def get_access_token_from_db():
    from datetime import datetime, timedelta
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).order_by(User.token_expires_at.desc()).limit(1))
        user = result.scalar_one_or_none()
        if not user or not user.access_token:
            return None
        now = datetime.now()
        # Check if token expires in more than 60 seconds
        if user.token_expires_at and user.token_expires_at > now + timedelta(seconds=60):
            return user.access_token
        # Try refresh
        if not (settings.AZURE_CLIENT_ID and settings.AZURE_TENANT_ID and settings.AZURE_CLIENT_SECRET):
            return None
        appc = msal.ConfidentialClientApplication(
            client_id=settings.AZURE_CLIENT_ID,
            client_credential=settings.AZURE_CLIENT_SECRET,
            authority=f"https://login.microsoftonline.com/{settings.AZURE_TENANT_ID}",
        )
        try:
            if user.refresh_token:
                refreshed = appc.acquire_token_by_refresh_token(
                    user.refresh_token, 
                    scopes=SCOPES
                )
                if "access_token" in refreshed:
                    user.access_token = refreshed["access_token"]
                    user.refresh_token = refreshed.get("refresh_token", user.refresh_token)
                    expires_in = int(refreshed.get("expires_in", 3600))
                    user.token_expires_at = datetime.now() + timedelta(seconds=expires_in)
                    db.add(user)
                    await db.commit()
                    return user.access_token
        except Exception:
            return None
        return None

scheduler = None

@app.on_event("startup")
async def on_startup():
    global scheduler
    scheduler = start_scheduler(get_access_token_from_db)

@app.on_event("shutdown")
async def on_shutdown():
    if scheduler:
        scheduler.shutdown()
