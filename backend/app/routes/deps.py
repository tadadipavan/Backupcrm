from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from ..database import get_db
from ..models.models import User

async def require_auth(db: AsyncSession = Depends(get_db)) -> User:
    result = await db.execute(select(User).order_by(User.token_expires_at.desc()).limit(1))
    user = result.scalar_one_or_none()
    if not user or not user.access_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    # Check if token expires within 30 seconds
    if user.token_expires_at and user.token_expires_at < datetime.now() + timedelta(seconds=30):
        raise HTTPException(status_code=401, detail="Session expired")
    return user
