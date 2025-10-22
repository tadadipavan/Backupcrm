import secrets
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..database import get_db
from ..models.models import Case, Message
from .deps import require_auth
from .utils import to_dict

router = APIRouter(prefix="/api/intake", tags=["intake"]) 

INTAKE_FIELDS = [
  "full_name","phone","email","rate","years_exp","years_exp_us","summary","education",
  "visa_status","dob","current_employer","skype","linkedin","current_location","last_project_location",
  "last4_ssn","relocate","availability_start","next3days_slots","visa_arrival_date","visa_on_arrival",
  "ref1","ref2","additional_docs"
]

@router.post("/send", dependencies=[Depends(require_auth)])
async def send_intake_form(case_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Case).where(Case.id == case_id))
    case = result.scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    if not case.intake_token:
        case.intake_token = secrets.token_urlsafe(24)
        await db.commit()
    # In a real system, email a link like /api/intake/form?token=...
    return {"status": "sent", "token": case.intake_token}

@router.get("/form")
async def intake_form(token: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Case).where(Case.intake_token == token))
    case = result.scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=404, detail="Invalid token")
    # Minimal HTML form for now (could be a frontend route in production)
    fields_html = ''.join([f'<label>{f}: <input name="{f}"/></label><br/>' for f in INTAKE_FIELDS])
    html = f"""
    <html><body>
    <h3>Intake Form</h3>
    <form method='post' action='/api/intake/submit?token={token}'>
      {fields_html}
      <button type='submit'>Submit</button>
    </form>
    </body></html>
    """
    return HTMLResponse(content=html)

@router.post("/submit")
async def submit_intake(token: str, payload: dict, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Case).where(Case.intake_token == token))
    case = result.scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=404, detail="Invalid token")
    case.intake_data = {k: payload.get(k) for k in INTAKE_FIELDS}
    from datetime import datetime
    case.intake_submitted_at = datetime.utcnow()
    await db.commit()
    return to_dict(case)
