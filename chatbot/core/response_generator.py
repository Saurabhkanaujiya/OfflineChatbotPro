from dataclasses import dataclass

from ai.knowledge_base import KnowledgeBase
from ai.llm_interface import LLMInterface
from core.memory_manager import MemoryManager
from plugins.custom_plugin_loader import PluginLoader


@dataclass
class ResponseGenerator:
    memory: MemoryManager
    plugins: PluginLoader

    def __post_init__(self) -> None:
        self.llm = LLMInterface()
        self.kb = KnowledgeBase(self.memory)

    def generate(self, user_id: str, message: str, intent: str) -> str:
        if intent == "remember":
            payload = message[len("remember "):].strip()
            if " is " in payload:
                key, value = payload.split(" is ", 1)
                self.memory.remember(user_id, key.strip(), value.strip())
                return f"Got it. I will remember that {key.strip()} is {value.strip()}."
            return "Use format: remember <key> is <value>"

        if intent == "recall":
            for key in ["favorite color", "name", "city", "goal"]:
                value = self.memory.recall(user_id, key)
                if value:
                    return f"You told me {key} is {value}."
            return "I do not have that in memory yet."

        history = self.memory.recent_messages(user_id, limit=8)
        context = self.kb.retrieve(message)
        return self.llm.generate(message=message, history=history, context=context)
