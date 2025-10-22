from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..database import get_db
from ..models.models import Candidate, Message
from .deps import require_auth
from .utils import list_to_dict, to_dict
from ..services.resume_parser_service import parse_resume_with_ai

router = APIRouter(prefix="/api/candidates", tags=["candidates"]) 

@router.get("", dependencies=[Depends(require_auth)])
async def list_candidates(
    db: AsyncSession = Depends(get_db),
    search: str | None = None,
    source: str | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    stmt = select(Candidate).order_by(Candidate.created_at.desc()).limit(limit).offset(offset)
    if search:
        like = f"%{search}%"
        stmt = stmt.where((Candidate.name.ilike(like)) | (Candidate.email.ilike(like)))
    if source:
        stmt = stmt.where(Candidate.source == source)
    result = await db.execute(stmt)
    items = result.scalars().all()
    return {"items": list_to_dict(items), "count": len(items)}

@router.get("/{candidate_id}", dependencies=[Depends(require_auth)])
async def get_candidate(candidate_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
    candidate = result.scalar_one_or_none()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return to_dict(candidate)

@router.post("", dependencies=[Depends(require_auth)])
async def create_candidate(body: dict, db: AsyncSession = Depends(get_db)):
    candidate = Candidate(**body)
    db.add(candidate)
    await db.commit()
    await db.refresh(candidate)
    return to_dict(candidate)

@router.patch("/{candidate_id}", dependencies=[Depends(require_auth)])
async def update_candidate(candidate_id: int, body: dict, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
    candidate = result.scalar_one_or_none()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    for k, v in body.items():
        if hasattr(candidate, k):
            setattr(candidate, k, v)
    await db.commit()
    await db.refresh(candidate)
    return to_dict(candidate)

@router.get("/{candidate_id}/resume", dependencies=[Depends(require_auth)])
async def get_resume(candidate_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
    candidate = result.scalar_one_or_none()
    if not candidate or not candidate.resume_data:
        raise HTTPException(status_code=404, detail="Resume not found")
    return {
        "filename": candidate.resume_filename,
        "content_type": candidate.resume_content_type,
        "data": candidate.resume_data.hex(),
    }

@router.get("/{candidate_id}/messages", dependencies=[Depends(require_auth)])
async def candidate_messages(candidate_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Message).where(Message.candidate_id == candidate_id).order_by(Message.created_at.desc()))
    items = result.scalars().all()
    return {"items": list_to_dict(items), "count": len(items)}

@router.post("/upload-resume", dependencies=[Depends(require_auth)])
async def upload_resume(
    file: UploadFile = File(...),
    candidate_id: int | None = None,
    db: AsyncSession = Depends(get_db)
):
    """Upload and parse a resume file"""
    # Validate file type
    if not file.filename.lower().endswith(('.pdf', '.docx')):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")
    
    # Read file data
    file_data = await file.read()
    
    # Parse the resume
    parsed_result = await parse_resume_with_ai(file_data, file.filename)
    
    if not parsed_result.parsing_success:
        raise HTTPException(status_code=400, detail=f"Failed to parse resume: {parsed_result.get('error', 'Unknown error')}")
    
    parsed_data = parsed_result.get('parsed', {})
    
    # If candidate_id is provided, update existing candidate
    if candidate_id:
        result = await db.execute(select(Candidate).where(Candidate.id == candidate_id))
        candidate = result.scalar_one_or_none()
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        # Update candidate with parsed data
        if parsed_data.get('candidate_name'):
            candidate.name = parsed_data['candidate_name']
        if parsed_data.get('email'):
            candidate.email = parsed_data['email']
        if parsed_data.get('phone'):
            candidate.phone = parsed_data['phone']
        if parsed_data.get('location'):
            candidate.location = parsed_data['location']
        if parsed_data.get('title'):
            candidate.title = parsed_data['title']
        
        # Store resume data
        candidate.resume_data = file_data
        candidate.resume_filename = file.filename
        candidate.resume_content_type = file.content_type
        
        await db.commit()
        await db.refresh(candidate)
        
        return {
            "status": "success",
            "message": "Resume uploaded and candidate updated successfully",
            "candidate_id": candidate.id,
            "parsed_data": parsed_data,
            "candidate": to_dict(candidate)
        }
    
    else:
        # Create new candidate from parsed data
        candidate_data = {
            "name": parsed_data.get('candidate_name', 'Unknown'),
            "email": parsed_data.get('email'),
            "phone": parsed_data.get('phone'),
            "location": parsed_data.get('location'),
            "title": parsed_data.get('title'),
            "source": "resume_upload",
            "resume_data": file_data,
            "resume_filename": file.filename,
            "resume_content_type": file.content_type
        }
        
        candidate = Candidate(**candidate_data)
        db.add(candidate)
        await db.commit()
        await db.refresh(candidate)
        
        return {
            "status": "success",
            "message": "Resume uploaded and new candidate created successfully",
            "candidate_id": candidate.id,
            "parsed_data": parsed_data,
            "candidate": to_dict(candidate)
        }

@router.post("/parse-resume", dependencies=[Depends(require_auth)])
async def parse_resume_only(file: UploadFile = File(...)):
    """Parse a resume file without saving to database"""
    # Validate file type
    if not file.filename.lower().endswith(('.pdf', '.docx')):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")
    
    # Read file data
    file_data = await file.read()
    
    # Parse the resume
    parsed_result = await parse_resume_with_ai(file_data, file.filename)
    
    if not parsed_result.parsing_success:
        raise HTTPException(status_code=400, detail=f"Failed to parse resume: {parsed_result.get('error', 'Unknown error')}")
    
    return {
        "status": "success",
        "message": "Resume parsed successfully",
        "filename": file.filename,
        "parsed_data": parsed_result.get('parsed', {}),
        "text_length": len(parsed_result.get('text', ''))
    }
