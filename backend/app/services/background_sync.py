import base64
import secrets
from typing import List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..models.models import Message, Case, Candidate
from .resume_parser_service import parse_resume_with_ai
from .graph_service import send_email_via_graph
from ..config import settings

async def process_resume_attachments(db: AsyncSession, message: Message, attachments: List[Dict], access_token: str):
    for att in attachments or []:
        if att.get("isInline"):
            continue
        name = att.get("name", "")
        lower = name.lower()
        if not (lower.endswith(".pdf") or lower.endswith(".docx") or lower.endswith(".doc")):
            continue
        content_bytes_b64 = att.get("contentBytes")
        if not content_bytes_b64:
            continue
        file_bytes = base64.b64decode(content_bytes_b64)
        parsed = await parse_resume_with_ai(file_bytes, name)
        if parsed.parsing_success:
            # Extract linkedin url placeholder
            linkedin = None
            if parsed.get("parsed"):
                txt = str(parsed["parsed"])[:2000]
                for token in ["linkedin.com/in/", "www.linkedin.com/in/"]:
                    if token in txt:
                        start = txt.find(token)
                        linkedin = txt[start: start+120]
                        break
            case = Case(
                candidate_id=message.candidate_id,
                candidate_email=message.sender,
                case_type="resume",
                status="New",
                subject=f"Resume from {message.sender}",
                description="Auto-created from email attachment",
                priority="Medium",
                resume_filename=name,
                resume_data=file_bytes,
                parsed_skills=parsed.get("parsed", {}).get("skills"),
                parsed_experience=parsed.get("parsed", {}).get("experience"),
                parsed_education=parsed.get("parsed", {}).get("education"),
                linkedin_url=linkedin,
                activity_log={"events": [{"type": "resume_parsed", "at": "now"}]},
            )
            db.add(case)
            await db.commit()
            await db.refresh(case)
            # Send acknowledgment email
            await send_resume_acknowledgment(db, message, parsed, access_token)
            # Send intake form link
            await send_intake_form_email(db, case, message.sender, access_token)

async def send_resume_acknowledgment(db: AsyncSession, message: Message, parsed_data: dict, access_token: str):
    # Only send once per candidate email
    prev_outbound = await db.execute(
        select(Message).where(
            Message.sender == settings.MAILBOX_EMAIL,
            Message.receiver == message.sender,
            Message.subject.ilike("%Thank you for your application%"),
        ).limit(1)
    )
    if prev_outbound.scalars().first():
        return

    candidate_name = parsed_data.get("parsed", {}).get("candidate_name") or message.sender
    subject = f"Thank you for your application - {candidate_name}"
    body = f"""
    <div style='font-family: Arial, sans-serif; color:#222;'>
      <p>Hi {candidate_name},</p>
      <p>Thank you for applying and sharing your resume. We have received your application for the role and our team will review it within the next few days.</p>
      <p>We appreciate your interest and will get back to you if your profile matches our requirements.</p>
      <p>Best regards,<br/><strong>Recruiting Team</strong><br/>Company Name</p>
    </div>
    """
    try:
        await send_email_via_graph(access_token, message.sender, subject, body)
        # Record outbound message
        outbound = Message(
            candidate_id=message.candidate_id,
            sender=settings.MAILBOX_EMAIL or "",
            receiver=message.sender,
            subject=subject,
            body=body,
            direction="outbound",
            status="sent",
            is_read=True,
        )
        db.add(outbound)
        await db.commit()
    except Exception:
        # Swallow errors to keep background job alive
        await db.rollback()
        return

async def send_intake_form_email(db: AsyncSession, case: Case, recipient_email: str, access_token: str):
    """Send intake form link to candidate after resume acknowledgment"""
    # Generate unique token if not exists
    if not case.intake_token:
        case.intake_token = secrets.token_urlsafe(32)
        db.add(case)
        await db.commit()
        await db.refresh(case)
    
    # Check if intake form email already sent
    prev_intake_email = await db.execute(
        select(Message).where(
            Message.sender == settings.MAILBOX_EMAIL,
            Message.receiver == recipient_email,
            Message.subject.ilike("%Complete Your Intake Form%"),
        ).limit(1)
    )
    if prev_intake_email.scalars().first():
        return
    
    # Build intake form URL
    intake_url = f"http://localhost:5001/intake?token={case.intake_token}"
    
    subject = "Complete Your Intake Form - Next Steps"
    body = f"""
    <div style='font-family: Arial, sans-serif; color:#222; max-width:600px;'>
      <h2 style='color:#2563eb;'>Next Steps: Complete Your Intake Form</h2>
      <p>Dear Candidate,</p>
      <p>Thank you for submitting your resume. To proceed with your application, please complete our candidate intake form.</p>
      <p>This form will help us gather additional information about your background, preferences, and availability.</p>
      <div style='margin: 30px 0; text-align: center;'>
        <a href='{intake_url}' 
           style='background-color:#2563eb; color:white; padding:12px 30px; text-decoration:none; border-radius:6px; display:inline-block; font-weight:600;'>
          Complete Intake Form
        </a>
      </div>
      <p>Alternatively, you can copy and paste this link into your browser:<br/>
      <a href='{intake_url}' style='color:#2563eb;'>{intake_url}</a></p>
      <p>The form should take approximately 5-10 minutes to complete. Please submit it at your earliest convenience.</p>
      <p>If you have any questions or issues accessing the form, please don't hesitate to reach out.</p>
      <p>Best regards,<br/><strong>Recruiting Team</strong><br/>Company Name</p>
    </div>
    """
    
    try:
        await send_email_via_graph(access_token, recipient_email, subject, body)
        # Record outbound message
        outbound = Message(
            candidate_id=case.candidate_id,
            sender=settings.MAILBOX_EMAIL or "",
            receiver=recipient_email,
            subject=subject,
            body=body,
            direction="outbound",
            status="sent",
            is_read=True,
        )
        db.add(outbound)
        await db.commit()
    except Exception as e:
        # Log error but don't break the flow
        print(f"Error sending intake form email: {e}")
        await db.rollback()
        return
