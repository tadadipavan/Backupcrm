from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, ForeignKey, Boolean, LargeBinary, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from ..database import Base

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(default=func.now())
    updated_at: Mapped[datetime] = mapped_column(default=func.now(), onupdate=func.now())

class Candidate(Base, TimestampMixin):
    __tablename__ = "candidates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[Optional[str]] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255), index=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50))
    title: Mapped[Optional[str]] = mapped_column(String(255))
    location: Mapped[Optional[str]] = mapped_column(String(255))
    resume_data: Mapped[Optional[bytes]] = mapped_column(LargeBinary)

    source: Mapped[Optional[str]] = mapped_column(String(50))
    candidate_type: Mapped[Optional[str]] = mapped_column(String(50))

    referrer_name: Mapped[Optional[str]] = mapped_column(String(255))
    referrer_email: Mapped[Optional[str]] = mapped_column(String(255))
    is_internal_referral: Mapped[bool] = mapped_column(Boolean, default=False)

    resume_filename: Mapped[Optional[str]] = mapped_column(String(255))
    resume_content_type: Mapped[Optional[str]] = mapped_column(String(100))

    intake_form_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    intake_form_sent_at: Mapped[Optional[datetime]] = mapped_column()
    intake_form_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    intake_form_completed_at: Mapped[Optional[datetime]] = mapped_column()

    messages: Mapped[list["Message"]] = relationship(back_populates="candidate")
    cases: Mapped[list["Case"]] = relationship(back_populates="candidate")

    __table_args__ = (
        Index("ix_candidates_email", "email"),
    )

class Message(Base, TimestampMixin):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    candidate_id: Mapped[Optional[int]] = mapped_column(ForeignKey("candidates.id", ondelete="SET NULL"), index=True)

    sender: Mapped[str] = mapped_column(String(255), index=True)
    receiver: Mapped[str] = mapped_column(String(255), index=True)
    subject: Mapped[Optional[str]] = mapped_column(String(500))
    body: Mapped[Optional[str]] = mapped_column()

    direction: Mapped[str] = mapped_column(String(20), index=True)  # inbound/outbound
    status: Mapped[str] = mapped_column(String(20), index=True)  # unread/read/replied

    graph_id: Mapped[Optional[str]] = mapped_column(String(255), unique=True, index=True)
    attachments: Mapped[Optional[dict]] = mapped_column(JSON)

    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)

    candidate: Mapped[Optional[Candidate]] = relationship(back_populates="messages")

    __table_args__ = (
        Index("ix_messages_graph_id", "graph_id"),
    )

class Case(Base, TimestampMixin):
    __tablename__ = "cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    candidate_id: Mapped[Optional[int]] = mapped_column(ForeignKey("candidates.id", ondelete="SET NULL"), index=True)
    candidate_email: Mapped[str] = mapped_column(String(255), index=True)

    case_type: Mapped[Optional[str]] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(50), index=True)
    subject: Mapped[Optional[str]] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column()
    priority: Mapped[Optional[str]] = mapped_column(String(50))

    resume_filename: Mapped[Optional[str]] = mapped_column(String(255))
    resume_data: Mapped[Optional[bytes]] = mapped_column(LargeBinary)

    parsed_skills: Mapped[Optional[dict]] = mapped_column(JSON)
    parsed_experience: Mapped[Optional[dict]] = mapped_column(JSON)
    parsed_education: Mapped[Optional[dict]] = mapped_column(JSON)

    # New fields for intake and logging
    linkedin_url: Mapped[Optional[str]] = mapped_column(String(512))
    activity_log: Mapped[Optional[dict]] = mapped_column(JSON)
    intake_data: Mapped[Optional[dict]] = mapped_column(JSON)
    intake_token: Mapped[Optional[str]] = mapped_column(String(128), unique=True, index=True)
    intake_submitted_at: Mapped[Optional[datetime]] = mapped_column()

    candidate: Mapped[Optional[Candidate]] = relationship(back_populates="cases")

class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    name: Mapped[Optional[str]] = mapped_column(String(255))
    azure_id: Mapped[Optional[str]] = mapped_column(String(255), index=True)

    access_token: Mapped[Optional[str]] = mapped_column()
    refresh_token: Mapped[Optional[str]] = mapped_column()
    token_expires_at: Mapped[Optional[datetime]] = mapped_column()

    last_login: Mapped[Optional[datetime]] = mapped_column()
