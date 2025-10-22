import os
from typing import List, Dict
from openai import AsyncOpenAI
from ..config import settings

class AIService:
    def __init__(self):
        self.provider = None
        self.client = None
        # Prefer Groq via OpenAI-compatible client
        groq_key = settings.GROQ_API_KEY
        openai_key = settings.OPENAI_API_KEY
        if groq_key:
            self.provider = "groq"
            self.client = AsyncOpenAI(api_key=groq_key, base_url="https://api.groq.com/openai/v1")
            self.model = settings.GROQ_MODEL
        elif openai_key:
            self.provider = "openai"
            self.client = AsyncOpenAI(api_key=openai_key)
            self.model = settings.OPENAI_MODEL
        else:
            self.provider = "none"

    async def _chat(self, messages: List[Dict[str, str]]) -> str:
        if not self.client:
            return "AI is not configured."
        try:
            resp = await self.client.chat.completions.create(model=self.model, messages=messages, temperature=0.2)
            return resp.choices[0].message.content
        except Exception as e:
            return f"AI error: {e}"

    async def summarize_conversation(self, messages_list: List[Dict]) -> str:
        prompt = "Summarize the following email thread in concise bullet points:\n" + str(messages_list)
        return await self._chat([{"role": "user", "content": prompt}])

    async def suggest_replies(self, email_context: Dict) -> List[str]:
        prompt = "Given this email, suggest three short, professional reply options as bullet points:\n" + str(email_context)
        text = await self._chat([{"role": "user", "content": prompt}])
        return [s.strip("- • ") for s in text.splitlines() if s.strip()]

    async def analyze_sentiment(self, text: str) -> str:
        prompt = "Classify sentiment (positive, neutral, negative) for this text: " + text
        return await self._chat([{"role": "user", "content": prompt}])

    async def parse_resume_content(self, resume_text: str) -> dict:
        prompt = (
            "Extract the following from this resume and return ONLY valid JSON with these exact keys: "
            "candidate_name, email, phone, location, title, skills, experience, education, summary. "
            "For skills, return an array of strings. For experience, return an array of objects with keys: company, title, duration. "
            "For education, return an array of objects with keys: degree, institution, year. "
            "Do not include any text before or after the JSON.\n\n"
            f"Resume text: {resume_text}"
        )
        content = await self._chat([{"role": "user", "content": prompt}])
        
        # Try to parse the JSON response
        try:
            import json
            # Clean the response in case there's extra text
            content = content.strip()
            if content.startswith("```json"):
                content = content.replace("```json", "").replace("```", "").strip()
            elif content.startswith("```"):
                content = content.replace("```", "").strip()
            
            parsed_data = json.loads(content)
            return parsed_data
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return {"raw": content, "parsing_error": "Failed to parse JSON response"}

ai_service = AIService()
