#!/usr/bin/env python3
"""Test script to debug resume parsing"""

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
from app.services.ai_service import ai_service

async def test_parsing():
    print("Starting resume parsing test...")
    
    # Test AI service first
    print(f"AI service provider: {ai_service.provider}")
    print(f"AI service client available: {ai_service.client is not None}")
    
    # Get a recent resume from the database
    conn = sqlite3.connect("crm_database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT resume_data, resume_filename FROM cases WHERE resume_data IS NOT NULL ORDER BY id DESC LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        print("No resume data found in database")
        return
    
    resume_data, filename = row
    print(f"Testing parsing for file: {filename}")
    print(f"Resume data size: {len(resume_data)} bytes")
    
    # Test the parsing
    try:
        result = await parse_resume_with_ai(resume_data, filename)
        print(f"Parsing success: {result.parsing_success}")
        print(f"Full result: {result}")
        
        if result.parsing_success:
            parsed = result.get('parsed', {})
            text = result.get('text', '')
            print(f"Extracted text length: {len(text)}")
            print(f"First 200 chars of text: {text[:200]}...")
            print(f"Parsed data type: {type(parsed)}")
            print(f"Parsed data: {parsed}")
        else:
            print(f"Parsing failed with error: {result.get('error')}")
            
    except Exception as e:
        print(f"Exception during parsing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_parsing())
