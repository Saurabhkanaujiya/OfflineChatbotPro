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
    _stats: dict[str, int] = field(default_factory=lambda: {"messages": 0, "errors": 0, "cache_hits": 0})

    def runtime_summary(self) -> str:
        return (
            f"model={self.llm.model} temp={self.llm.temperature:.2f} "
            f"style={self.conversation.prompts.response_style} ctx={self.conversation.max_context_messages}"
        )

    def _handle_runtime_command(self, user_input: str) -> CommandResult | None:
        text = user_input.strip()
        if not text.startswith("/"):
            return None

        parts = text.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1].strip() if len(parts) > 1 else ""

        if cmd == "/style":
            if not arg:
                return CommandResult(True, f"Current style: {self.conversation.prompts.response_style}")
            if arg.lower() not in {"concise", "balanced", "detailed"}:
                return CommandResult(True, "Usage: /style concise|balanced|detailed")
            self.conversation.prompts.set_style(arg)
            self._cache.clear()
            return CommandResult(True, f"Style set to: {arg.lower()}")

        if cmd == "/temperature":
            if not arg:
                return CommandResult(True, f"Current temperature: {self.llm.temperature:.2f}")
            try:
                t = float(arg)
            except ValueError:
                return CommandResult(True, "Usage: /temperature <0.0-2.0>")
            if t < 0.0 or t > 2.0:
                return CommandResult(True, "Temperature must be between 0.0 and 2.0")
            self.llm.temperature = t
            self._cache.clear()
            return CommandResult(True, f"Temperature set to: {t:.2f}")

        if cmd == "/context":
            if not arg:
                return CommandResult(True, f"Current context window: {self.conversation.max_context_messages}")
            try:
                c = int(arg)
            except ValueError:
                return CommandResult(True, "Usage: /context <2-50>")
            self.conversation.set_max_context_messages(c)
            self._cache.clear()
            return CommandResult(True, f"Context window set to: {self.conversation.max_context_messages}")

        if cmd == "/cache":
            if arg.lower() == "clear":
                self._cache.clear()
                return CommandResult(True, "Response cache cleared.")
            return CommandResult(True, f"Cache entries: {len(self._cache)} (use /cache clear)")

        if cmd == "/stats":
            return CommandResult(
                True,
                f"messages={self._stats['messages']} errors={self._stats['errors']} "
                f"cache_hits={self._stats['cache_hits']} {self.runtime_summary()}",
            )

        return None

    def handle(self, user_input: str) -> tuple[CommandResult | None, Generator[str, None, None] | None]:
        logger.info("USER: %s", user_input)

        runtime_cmd = self._handle_runtime_command(user_input)
        if runtime_cmd is not None:
            return runtime_cmd, None

        cmd = self.commands.handle(user_input)
        if cmd.handled:
            return cmd, None

        self._stats["messages"] += 1

        prompt = self.conversation.build_prompt(user_input)
        cache_key = f"{self.llm.model}|{prompt}"

        if cache_key in self._cache:
            cached = self._cache[cache_key]
            self._stats["cache_hits"] += 1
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
                self._stats["errors"] += 1
                logger.exception("LLM streaming error: %s", exc)
                err = f"[ERROR] {exc}"
                yield err

        return None, stream()
