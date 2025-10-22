from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from ..database import get_db
from ..models.models import Case, Candidate
from .deps import require_auth
from .utils import list_to_dict, to_dict

router = APIRouter(prefix="/api/cases", tags=["cases"]) 

@router.get("", dependencies=[Depends(require_auth)])
async def list_cases(
    db: AsyncSession = Depends(get_db),
    status: str | None = None,
    priority: str | None = None,
    assigned_to: str | None = None,
):
    # Load cases with candidate relationship data
    stmt = select(Case).options(selectinload(Case.candidate)).order_by(Case.created_at.desc())
    if status:
        stmt = stmt.where(Case.status == status)
    if priority:
        stmt = stmt.where(Case.priority == priority)
    if assigned_to:
        stmt = stmt.where(Case.assigned_to == assigned_to)
    
    result = await db.execute(stmt)
    cases = result.scalars().all()
    
    # Transform cases to include candidate details
    enhanced_cases = []
    for case in cases:
        case_dict = to_dict(case)
        
        # Add candidate information if available
        if case.candidate:
            case_dict['candidate'] = {
                'id': case.candidate.id,
                'name': case.candidate.name,
                'email': case.candidate.email,
                'phone': case.candidate.phone,
                'linkedin': getattr(case.candidate, 'linkedin_url', None),
                'referrer_name': case.candidate.referrer_name,
                'referrer_email': case.candidate.referrer_email,
                'has_resume': bool(case.candidate.resume_data or case.resume_data),
                'resume_filename': case.candidate.resume_filename or case.resume_filename
            }
        else:
            # If no candidate linked, try to create basic info from case data
            case_dict['candidate'] = {
                'id': None,
                'name': case_dict.get('subject', '').replace('Resume from ', ''),
                'email': case.candidate_email,
                'phone': None,
                'linkedin': case.linkedin_url,
                'referrer_name': None,
                'referrer_email': None,
                'has_resume': bool(case.resume_data),
                'resume_filename': case.resume_filename
            }
        
        # Add activity logs and timestamps
        case_dict['activity_logs'] = case.activity_log or []
        case_dict['handled_by'] = case_dict.get('assigned_to')
        case_dict['created_datetime'] = case_dict.get('created_at')
        case_dict['updated_datetime'] = case_dict.get('updated_at')
        
        enhanced_cases.append(case_dict)
    
    return {"items": enhanced_cases, "count": len(enhanced_cases)}

@router.get("/{case_id}", dependencies=[Depends(require_auth)])
async def get_case(case_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Case).where(Case.id == case_id))
    case = result.scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return to_dict(case)

@router.post("", dependencies=[Depends(require_auth)])
async def create_case(body: dict, db: AsyncSession = Depends(get_db)):
    case = Case(**body)
    db.add(case)
    await db.commit()
    await db.refresh(case)
    return to_dict(case)

@router.patch("/{case_id}", dependencies=[Depends(require_auth)])
async def update_case(case_id: int, body: dict, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Case).where(Case.id == case_id))
    case = result.scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    for k, v in body.items():
        if hasattr(case, k):
            setattr(case, k, v)
    await db.commit()
    await db.refresh(case)
    return to_dict(case)

@router.post("/{case_id}/activities", dependencies=[Depends(require_auth)])
async def add_activity(case_id: int, body: dict):
    return {"status": "ok", "case_id": case_id, "activity": body}

@router.get("/{case_id}/resume", dependencies=[Depends(require_auth)])
async def get_case_resume(case_id: int, db: AsyncSession = Depends(get_db)):
    """Get resume data for a case"""
    result = await db.execute(
        select(Case).options(selectinload(Case.candidate)).where(Case.id == case_id)
    )
    case = result.scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Check if resume exists in case or candidate
    resume_data = None
    resume_filename = None
    resume_content_type = None
    
    if case.resume_data:
        resume_data = case.resume_data
        resume_filename = case.resume_filename
        resume_content_type = "application/pdf"  # Default for case resumes
    elif case.candidate and case.candidate.resume_data:
        resume_data = case.candidate.resume_data
        resume_filename = case.candidate.resume_filename
        resume_content_type = case.candidate.resume_content_type
    
    if not resume_data:
        raise HTTPException(status_code=404, detail="Resume not found for this case")
    
    return {
        "filename": resume_filename,
        "content_type": resume_content_type,
        "data": resume_data.hex(),
    }

@router.get("/{case_id}/details", dependencies=[Depends(require_auth)])
async def get_case_details(case_id: int, db: AsyncSession = Depends(get_db)):
    """Get detailed case information including candidate and activity logs"""
    result = await db.execute(
        select(Case).options(selectinload(Case.candidate)).where(Case.id == case_id)
    )
    case = result.scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    case_dict = to_dict(case)
    
    # Enhanced candidate information
    if case.candidate:
        case_dict['candidate'] = {
            'id': case.candidate.id,
            'name': case.candidate.name,
            'email': case.candidate.email,
            'phone': case.candidate.phone,
            'title': case.candidate.title,
            'location': case.candidate.location,
            'linkedin': getattr(case.candidate, 'linkedin_url', None),
            'referrer_name': case.candidate.referrer_name,
            'referrer_email': case.candidate.referrer_email,
            'is_internal_referral': case.candidate.is_internal_referral,
            'source': case.candidate.source,
            'has_resume': bool(case.candidate.resume_data),
            'resume_filename': case.candidate.resume_filename,
            'created_at': case.candidate.created_at.isoformat() if case.candidate.created_at else None,
            'updated_at': case.candidate.updated_at.isoformat() if case.candidate.updated_at else None
        }
    
    # Parsed resume data
    case_dict['parsed_data'] = {
        'skills': case.parsed_skills or [],
        'experience': case.parsed_experience or [],
        'education': case.parsed_education or []
    }
    
    # Activity logs and handling information
    case_dict['activity_logs'] = case.activity_log or []
    case_dict['has_resume'] = bool(case.resume_data or (case.candidate and case.candidate.resume_data))
    
    return case_dict
