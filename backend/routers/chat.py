from fastapi import APIRouter
from pydantic import BaseModel, Field

from agent.genie import chat_with_twiggy

router = APIRouter(prefix="/chat", tags=["Twiggy AI Chat"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)


@router.post("/")
def chat(request: ChatRequest):
    return chat_with_twiggy(request.message)