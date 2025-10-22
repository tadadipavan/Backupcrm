import os
from typing import Optional
from pydantic import BaseModel
from dotenv import load_dotenv
from pathlib import Path

# Load backend/.env explicitly
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(ENV_PATH)

class Settings(BaseModel):
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./crm_database.db")
    AZURE_CLIENT_ID: Optional[str] = os.getenv("AZURE_CLIENT_ID")
    AZURE_TENANT_ID: Optional[str] = os.getenv("AZURE_TENANT_ID")
    AZURE_CLIENT_SECRET: Optional[str] = os.getenv("AZURE_CLIENT_SECRET")
    AZURE_REDIRECT_URI: Optional[str] = os.getenv("AZURE_REDIRECT_URI")

    MAILBOX_EMAIL: Optional[str] = os.getenv("MAILBOX_EMAIL")
    INBOX_SYNC_INTERVAL: int = int(os.getenv("INBOX_SYNC_INTERVAL", "60"))

    GROQ_API_KEY: Optional[str] = os.getenv("GROQ_API_KEY")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

settings = Settings()
