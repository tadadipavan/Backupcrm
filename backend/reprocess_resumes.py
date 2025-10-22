#!/usr/bin/env python3
"""Script to reprocess existing resume data and update parsed fields"""

import asyncio
import sqlite3
import sys
import os
from pathlib import Path

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
from dotenv import load_dotenv
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_PATH)

from app.services.resume_parser_service import parse_resume_with_ai
from app.database import AsyncSessionLocal
from app.models.models import Case
from sqlalchemy import select

async def reprocess_existing_resumes():
    print("Starting reprocessing of existing resume data...")
    
    try:
        async with AsyncSessionLocal() as db:
            print("Database connection established")
            
            # Get all cases with resume data but no parsed fields
            result = await db.execute(
                select(Case).where(
                    Case.resume_data.isnot(None)
                ).order_by(Case.id.desc()).limit(5)
            )
            cases = result.scalars().all()
            
            print(f"Found {len(cases)} cases to reprocess")
            
            for case in cases:
                print(f"\nProcessing case {case.id} for {case.candidate_email}")
                print(f"Resume file: {case.resume_filename}")
                
                if case.resume_data and case.resume_filename:
                    try:
                        # Parse the resume
                        parsed = await parse_resume_with_ai(case.resume_data, case.resume_filename)
                        
                        if parsed.parsing_success:
                            parsed_data = parsed.get('parsed', {})
                            print(f"Parsing successful!")
                            print(f"Skills: {parsed_data.get('skills', [])}")
                            print(f"Experience count: {len(parsed_data.get('experience', []))}")
                            print(f"Education count: {len(parsed_data.get('education', []))}")
                            
                            # Update the case with parsed data
                            case.parsed_skills = parsed_data.get('skills')
                            case.parsed_experience = parsed_data.get('experience')
                            case.parsed_education = parsed_data.get('education')
                            
                            db.add(case)
                            await db.commit()
                            print(f"Case {case.id} updated successfully!")
                        else:
                            print(f"Parsing failed: {parsed.get('error', 'Unknown error')}")
                    except Exception as e:
                        print(f"Error processing case {case.id}: {e}")
                        import traceback
                        traceback.print_exc()
            
            print(f"\nReprocessing complete!")
            
    except Exception as e:
        print(f"Database error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(reprocess_existing_resumes())
