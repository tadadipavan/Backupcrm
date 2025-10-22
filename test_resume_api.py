#!/usr/bin/env python3
"""Test script for resume parsing API endpoints"""

import asyncio
import aiohttp
import json
import sys
import os
from pathlib import Path

# Add the backend directory to Python path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

# Load environment variables
from dotenv import load_dotenv
ENV_PATH = Path(__file__).parent / "backend" / ".env"
if ENV_PATH.exists():
    load_dotenv(ENV_PATH)

# Test configuration
BASE_URL = "http://localhost:8000"
TEST_RESUME_PATH = Path(__file__).parent / "test_resume.txt"

async def test_auth():
    """Test authentication and get token"""
    print("1. Testing authentication...")
    
    async with aiohttp.ClientSession() as session:
        # Try to get a token (using dummy credentials for testing)
        auth_data = {
            "username": "test@example.com",
            "password": "testpassword"
        }
        
        async with session.post(f"{BASE_URL}/auth/login", json=auth_data) as response:
            if response.status == 200:
                result = await response.json()
                token = result.get("access_token")
                print(f"✓ Authentication successful, token: {token[:20]}...")
                return token
            else:
                print(f"✗ Authentication failed: {response.status}")
                # For testing, we'll create a dummy token
                print("Using dummy token for API testing...")
                return "dummy_token_for_testing"

async def test_parse_resume_endpoint(token):
    """Test the resume parsing endpoint without saving"""
    print("\n2. Testing resume parsing endpoint...")
    
    if not TEST_RESUME_PATH.exists():
        print(f"✗ Test resume file not found: {TEST_RESUME_PATH}")
        return None
    
    headers = {"Authorization": f"Bearer {token}"}
    
    async with aiohttp.ClientSession() as session:
        # Create form data for file upload
        data = aiohttp.FormData()
        data.add_field('file', 
                      open(TEST_RESUME_PATH, 'rb'), 
                      filename='test_resume.txt',
                      content_type='text/plain')
        
        try:
            async with session.post(f"{BASE_URL}/api/candidates/parse-resume", 
                                  data=data, 
                                  headers=headers) as response:
                result = await response.json()
                
                if response.status == 200:
                    print(f"✓ Resume parsing successful!")
                    print(f"  Filename: {result.get('filename')}")
                    print(f"  Text length: {result.get('text_length')}")
                    
                    parsed_data = result.get('parsed_data', {})
                    print(f"  Parsed name: {parsed_data.get('candidate_name')}")
                    print(f"  Parsed email: {parsed_data.get('email')}")
                    print(f"  Parsed phone: {parsed_data.get('phone')}")
                    print(f"  Skills count: {len(parsed_data.get('skills', []))}")
                    print(f"  Experience count: {len(parsed_data.get('experience', []))}")
                    print(f"  Education count: {len(parsed_data.get('education', []))}")
                    
                    return parsed_data
                else:
                    print(f"✗ Resume parsing failed: {response.status}")
                    print(f"  Response: {result}")
                    return None
        except Exception as e:
            print(f"✗ Error during resume parsing: {e}")
            return None

async def test_upload_resume_endpoint(token):
    """Test the resume upload endpoint (creates new candidate)"""
    print("\n3. Testing resume upload endpoint (new candidate)...")
    
    if not TEST_RESUME_PATH.exists():
        print(f"✗ Test resume file not found: {TEST_RESUME_PATH}")
        return None
    
    headers = {"Authorization": f"Bearer {token}"}
    
    async with aiohttp.ClientSession() as session:
        # Create form data for file upload
        data = aiohttp.FormData()
        data.add_field('file', 
                      open(TEST_RESUME_PATH, 'rb'), 
                      filename='test_resume.txt',
                      content_type='text/plain')
        
        try:
            async with session.post(f"{BASE_URL}/api/candidates/upload-resume", 
                                  data=data, 
                                  headers=headers) as response:
                result = await response.json()
                
                if response.status == 200:
                    print(f"✓ Resume upload successful!")
                    print(f"  Candidate ID: {result.get('candidate_id')}")
                    print(f"  Message: {result.get('message')}")
                    
                    candidate = result.get('candidate', {})
                    print(f"  Created candidate: {candidate.get('name')} ({candidate.get('email')})")
                    
                    return result.get('candidate_id')
                else:
                    print(f"✗ Resume upload failed: {response.status}")
                    print(f"  Response: {result}")
                    return None
        except Exception as e:
            print(f"✗ Error during resume upload: {e}")
            return None

async def test_get_candidates(token):
    """Test getting the list of candidates"""
    print("\n4. Testing candidates list endpoint...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{BASE_URL}/api/candidates", 
                                 headers=headers) as response:
                result = await response.json()
                
                if response.status == 200:
                    print(f"✓ Candidates list retrieved successfully!")
                    print(f"  Total candidates: {result.get('count', 0)}")
                    
                    items = result.get('items', [])
                    if items:
                        latest = items[0]  # First item (most recent)
                        print(f"  Latest candidate: {latest.get('name')} ({latest.get('email')})")
                        print(f"  Source: {latest.get('source')}")
                        print(f"  Has resume: {'Yes' if latest.get('resume_filename') else 'No'}")
                    
                    return result
                else:
                    print(f"✗ Failed to get candidates: {response.status}")
                    print(f"  Response: {result}")
                    return None
        except Exception as e:
            print(f"✗ Error getting candidates: {e}")
            return None

async def test_get_resume_data(token, candidate_id):
    """Test getting resume data for a candidate"""
    print(f"\n5. Testing resume data endpoint for candidate {candidate_id}...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{BASE_URL}/api/candidates/{candidate_id}/resume", 
                                 headers=headers) as response:
                
                if response.status == 200:
                    result = await response.json()
                    print(f"✓ Resume data retrieved successfully!")
                    print(f"  Filename: {result.get('filename')}")
                    print(f"  Content type: {result.get('content_type')}")
                    print(f"  Data length: {len(result.get('data', '')) // 2} bytes")  # hex data
                    
                    return result
                else:
                    result = await response.json()
                    print(f"✗ Failed to get resume data: {response.status}")
                    print(f"  Response: {result}")
                    return None
        except Exception as e:
            print(f"✗ Error getting resume data: {e}")
            return None

async def main():
    """Run all tests"""
    print("=== Resume Parsing API Test Suite ===\n")
    
    # Test authentication
    token = await test_auth()
    if not token:
        print("Cannot proceed without authentication token")
        return
    
    # Test resume parsing without saving
    parsed_data = await test_parse_resume_endpoint(token)
    
    # Test resume upload with candidate creation
    candidate_id = await test_upload_resume_endpoint(token)
    
    # Test getting candidates list
    await test_get_candidates(token)
    
    # Test getting resume data if we have a candidate ID
    if candidate_id:
        await test_get_resume_data(token, candidate_id)
    
    print("\n=== Test Suite Complete ===")

if __name__ == "__main__":
    asyncio.run(main())
