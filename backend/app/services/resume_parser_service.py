from typing import Optional
from PyPDF2 import PdfReader
from docx import Document
from io import BytesIO
from .ai_service import ai_service

class ParsedResumeData(dict):
    @property
    def parsing_success(self) -> bool:
        return self.get("parsing_success", False)

async def parse_resume_with_ai(file_data: bytes, filename: str, ai=ai_service) -> ParsedResumeData:
    text = ""
    try:
        if filename.lower().endswith(".pdf"):
            reader = PdfReader(BytesIO(file_data))
            for page in reader.pages:
                text += page.extract_text() or ""
        elif filename.lower().endswith((".docx",)):
            doc = Document(BytesIO(file_data))
            text = "\n".join([p.text for p in doc.paragraphs])
        else:
            return ParsedResumeData(parsing_success=False, error="Unsupported file format")
        parsed = await ai.parse_resume_content(text)
        return ParsedResumeData(parsing_success=True, text=text, parsed=parsed)
    except Exception as e:
        return ParsedResumeData(parsing_success=False, error=str(e))
