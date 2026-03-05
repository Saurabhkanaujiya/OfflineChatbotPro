from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class SecurityConfig(BaseModel):
    allow_system_commands: bool = False
    max_command_length: int = 200


class AppConfig(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "IntelliChat"
    log_level: str = "INFO"
    llm_provider: str = "mock"
    llm_model: str = "gpt-4o-mini"
    openai_api_key: str | None = None
    sqlite_path: str = "chatbot.db"
    embedding_model: str = "all-MiniLM-L6-v2"
    top_k: int = 3
    fastapi_host: str = "127.0.0.1"
    fastapi_port: int = 8000
    security: SecurityConfig = SecurityConfig()


settings = AppConfig()
