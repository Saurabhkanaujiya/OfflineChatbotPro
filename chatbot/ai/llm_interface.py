from dataclasses import dataclass

from config import settings


@dataclass
class LLMInterface:
    def generate(self, message: str, history: list[tuple[str, str]], context: list[str]) -> str:
        if settings.llm_provider == "mock":
            return f"[MockAI] I understood: '{message}'. Context docs: {len(context)}"
        return "LLM provider adapter not implemented in this starter."
