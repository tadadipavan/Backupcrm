import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.models import Message, Candidate
from app.services.graph_service import fetch_emails_from_graph
from app.services.background_sync import process_resume_attachments
from app.config import settings

async def sync_once(access_token: str):
    async with AsyncSessionLocal() as db:
        print(f"[EMAIL SYNC] Fetching emails from Graph API...")
        emails = await fetch_emails_from_graph(access_token, limit=50)
        print(f"[EMAIL SYNC] Fetched {len(emails)} emails from Graph API")
        
        for e in emails:
            graph_id = e.get('id')
            # Skip if exists
            existing = await db.execute(select(Message).where(Message.graph_id == graph_id))
            if existing.scalar_one_or_none():
                continue
            sender_addr = (e.get('from') or {}).get('address')
            to_list = e.get('to') or []
            to_addresses = [t.get('address') for t in to_list]
            direction = 'inbound' if (settings.MAILBOX_EMAIL and settings.MAILBOX_EMAIL.lower() in [a.lower() for a in to_addresses]) else 'outbound'
            # Smart candidate creation
            company_domain = (settings.MAILBOX_EMAIL or "").split('@')[-1]
            has_resume = any([(att.get('isInline') is False) and (att.get('name','').lower().endswith(('.pdf','.doc','.docx'))) for att in (e.get('attachments') or [])])
            is_inbound = direction == 'inbound'
            is_external = company_domain and sender_addr and not sender_addr.lower().endswith(f"@{company_domain.lower()}")
            # find or create candidate
            candidate_id = None
            if has_resume and is_inbound and is_external and sender_addr:
                exist_c = await db.execute(select(Candidate).where(Candidate.email == sender_addr))
                cand = exist_c.scalar_one_or_none()
                if not cand:
                    cand = Candidate(name=(e.get('from') or {}).get('name'), email=sender_addr, source='email')
                    db.add(cand)
                    await db.commit()
                    await db.refresh(cand)
                candidate_id = cand.id

            msg = Message(
                candidate_id=candidate_id,
                sender=sender_addr or '',
                receiver=','.join(to_addresses),
                subject=e.get('subject'),
                body=e.get('body'),
                direction=direction,
                status='unread' if direction=='inbound' else 'sent',
                graph_id=graph_id,
                attachments=e.get('attachments'),
            )
            db.add(msg)
            await db.commit()
            await db.refresh(msg)
            # process attachments for resume
            await process_resume_attachments(db, msg, e.get('attachments'), access_token)


def start_scheduler(access_token_provider):
    scheduler = AsyncIOScheduler()

    async def job_wrapper():
        try:
            token = await access_token_provider()
            if token:
                print(f"[EMAIL SYNC] Starting email sync...")
                await sync_once(token)
                print(f"[EMAIL SYNC] Email sync completed successfully")
            else:
                print("[EMAIL SYNC] No access token available, skipping sync")
        except Exception as e:
            print(f"[EMAIL SYNC ERROR] {str(e)}")
            import traceback
            traceback.print_exc()

    # AsyncIOScheduler can directly schedule async functions
    scheduler.add_job(job_wrapper, 'interval', seconds=settings.INBOX_SYNC_INTERVAL)
    scheduler.start()
    print(f"[SCHEDULER] Email sync scheduler started (interval: {settings.INBOX_SYNC_INTERVAL}s)")
    return scheduler
