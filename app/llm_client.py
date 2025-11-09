# app/llm_client.py

import httpx
from app.config import settings


async def llm_client(prompt: str) -> str:
    """
    Send a simple completion request to your local LLM endpoint.
    Assumes llama.cpp-like HTTP API.
    """
    payload = {
        "prompt": prompt,
        "max_tokens": 128,
        "temperature": 0.7,
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(settings.LLM_ENDPOINT, json=payload, timeout=60.0)
        resp.raise_for_status()
        data = resp.json()
        # adjust depending on your llama.cpp server response
        return data.get("content") or data.get("text") or str(data)

