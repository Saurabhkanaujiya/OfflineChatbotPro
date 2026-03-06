from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "OfflineChatbot"
    ollama_base_url: str = "http://127.0.0.1:11434"
    default_model: str = "llama2:latest"
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    request_timeout_seconds: int = 120
    max_tokens: int = 256

    max_context_messages: int = 14
    memory_file: Path = Path("memory/chat_history.json")
    sqlite_file: Path = Path("memory/knowledge.db")

    system_prompt: str = (
        "You are an intelligent offline AI assistant running locally on the user's computer. "
        "You help with programming, productivity, research, and problem solving."
    )


settings = Settings()
