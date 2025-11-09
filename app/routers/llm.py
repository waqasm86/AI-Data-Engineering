# app/routers/llm.py

from fastapi import APIRouter
from pydantic import BaseModel
from ..llm_client import llm_client

router = APIRouter(prefix="/llm", tags=["llm"])


class LLMRequest(BaseModel):
    prompt: str


@router.post("/completion")
async def completion(body: LLMRequest):
    text = await llm_client(body.prompt)
    return {"completion": text}

