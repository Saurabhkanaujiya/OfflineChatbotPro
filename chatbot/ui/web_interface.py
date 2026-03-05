from fastapi import FastAPI
from pydantic import BaseModel

from core.chatbot_engine import ChatbotEngine

app = FastAPI(title="IntelliChat API")
bot = ChatbotEngine.build_default()


class ChatRequest(BaseModel):
    user_id: str
    message: str


class ChatResponse(BaseModel):
    response: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    response = bot.process(user_id=payload.user_id, message=payload.message)
    return ChatResponse(response=response)
