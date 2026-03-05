from dataclasses import dataclass

from core.memory_manager import MemoryManager
from core.prompt_manager import PromptManager


@dataclass
class ConversationManager:
    memory: MemoryManager
    prompts: PromptManager
    max_context_messages: int

    def set_max_context_messages(self, value: int) -> None:
        self.max_context_messages = max(2, min(50, value))

    def build_prompt(self, user_input: str) -> str:
        history = self.memory.get_recent(self.max_context_messages)
        facts = self.memory.all_facts()
        return self.prompts.build(history=history, user_input=user_input, facts=facts)

    def add_turn(self, user_input: str, assistant_output: str) -> None:
        self.memory.append_message("user", user_input)
        self.memory.append_message("assistant", assistant_output)
