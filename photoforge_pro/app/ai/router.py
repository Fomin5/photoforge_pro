import asyncio
import openai
import google.generativeai as genai
import anthropic
from app.config import Config

openai_client = openai.AsyncOpenAI(api_key=Config.OPENAI_KEY) if Config.OPENAI_KEY else None
claude_client = anthropic.AsyncAnthropic(api_key=Config.CLAUDE_KEY) if Config.CLAUDE_KEY else None
if Config.GEMINI_KEY:
    genai.configure(api_key=Config.GEMINI_KEY)

class AIRouter:
    @staticmethod
    async def generate_text(model: str, prompt: str) -> str:
        if model in ["gpt4", "gpt3.5"] and openai_client:
            model_name = "gpt-4" if model == "gpt4" else "gpt-3.5-turbo"
            resp = await openai_client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500
            )
            return resp.choices[0].message.content
        
        if model == "claude" and claude_client:
            resp = await claude_client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            return resp.content[0].text
        
        if model == "gemini" and Config.GEMINI_KEY:
            m = genai.GenerativeModel("gemini-2.0-flash")
            resp = await asyncio.to_thread(m.generate_content, prompt)
            return resp.text
        
        return "Модель временно недоступна"
