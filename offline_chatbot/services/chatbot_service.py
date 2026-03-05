import logging
from dataclasses import dataclass, field
from typing import Generator

from core.conversation_manager import ConversationManager
from core.llm_engine import LLMEngine
from services.command_handler import CommandHandler, CommandResult


logger = logging.getLogger("offline_chatbot")


@dataclass
class ChatbotService:
    conversation: ConversationManager
    llm: LLMEngine
    commands: CommandHandler
    _cache: dict[str, str] = field(default_factory=dict)

    def handle(self, user_input: str) -> tuple[CommandResult | None, Generator[str, None, None] | None]:
        logger.info("USER: %s", user_input)
        cmd = self.commands.handle(user_input)
        if cmd.handled:
            return cmd, None

        prompt = self.conversation.build_prompt(user_input)
        cache_key = f"{self.llm.model}|{prompt}"

        if cache_key in self._cache:
            cached = self._cache[cache_key]
            logger.info("ASSISTANT (cache hit): %s", cached)

            def cached_stream() -> Generator[str, None, None]:
                yield cached

            return None, cached_stream()

        def stream() -> Generator[str, None, None]:
            chunks: list[str] = []
            try:
                for token in self.llm.stream_generate(prompt=prompt, system_prompt=self.conversation.prompts.system_prompt):
                    chunks.append(token)
                    yield token
                full = "".join(chunks)
                self._cache[cache_key] = full
                self.conversation.add_turn(user_input=user_input, assistant_output=full)
                logger.info("ASSISTANT: %s", full)
            except Exception as exc:
                logger.exception("LLM streaming error: %s", exc)
                err = f"[ERROR] {exc}"
                yield err

        return None, stream()
