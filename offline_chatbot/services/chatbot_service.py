import json
import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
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
    profile_store_path: Path = Path("memory/runtime_profiles.json")
    _cache: dict[str, str] = field(default_factory=dict)
    _stats: dict[str, int] = field(default_factory=lambda: {"messages": 0, "errors": 0, "cache_hits": 0, "responses": 0})
    _perf: dict[str, float] = field(default_factory=lambda: {"last_ms": 0.0, "total_ms": 0.0})

    def runtime_summary(self) -> str:
        return (
            f"model={self.llm.model} temp={self.llm.temperature:.2f} max_tokens={self.llm.max_tokens} "
            f"style={self.conversation.prompts.response_style} ctx={self.conversation.max_context_messages}"
        )

    def clear_cache(self) -> None:
        self._cache.clear()

    def new_chat(self) -> None:
        self.conversation.memory.clear_session()
        self._cache.clear()

    def _avg_ms(self) -> float:
        count = max(1, self._stats["responses"])
        return self._perf["total_ms"] / count

    def _load_profiles(self) -> dict[str, dict[str, str | float | int]]:
        self.profile_store_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.profile_store_path.exists():
            self.profile_store_path.write_text("{}\n", encoding="utf-8")
            return {}
        try:
            data = json.loads(self.profile_store_path.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def _save_profiles(self, profiles: dict[str, dict[str, str | float | int]]) -> None:
        self.profile_store_path.parent.mkdir(parents=True, exist_ok=True)
        self.profile_store_path.write_text(json.dumps(profiles, indent=2), encoding="utf-8")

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

        if cmd == "/max-tokens":
            if not arg:
                return CommandResult(True, f"Current max tokens: {self.llm.max_tokens}")
            try:
                n = int(arg)
            except ValueError:
                return CommandResult(True, "Usage: /max-tokens <64-2048>")
            if n < 64 or n > 2048:
                return CommandResult(True, "max-tokens must be between 64 and 2048")
            self.llm.max_tokens = n
            self._cache.clear()
            return CommandResult(True, f"Max tokens set to: {n}")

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
                f"messages={self._stats['messages']} responses={self._stats['responses']} "
                f"errors={self._stats['errors']} cache_hits={self._stats['cache_hits']} "
                f"last_ms={self._perf['last_ms']:.1f} avg_ms={self._avg_ms():.1f} {self.runtime_summary()}",
            )

        if cmd == "/profile":
            if not arg:
                return CommandResult(True, "Usage: /profile save <name> | /profile load <name> | /profile list")

            p = arg.split(maxsplit=1)
            action = p[0].lower()
            name = p[1].strip().lower() if len(p) > 1 else ""
            profiles = self._load_profiles()

            if action == "list":
                names = sorted(profiles.keys())
                return CommandResult(True, "\n".join(names) if names else "No saved profiles.")

            if action == "save":
                if not name:
                    return CommandResult(True, "Usage: /profile save <name>")
                profiles[name] = {
                    "model": self.llm.model,
                    "temperature": self.llm.temperature,
                    "max_tokens": self.llm.max_tokens,
                    "style": self.conversation.prompts.response_style,
                    "context": self.conversation.max_context_messages,
                }
                self._save_profiles(profiles)
                return CommandResult(True, f"Profile saved: {name}")

            if action == "load":
                if not name:
                    return CommandResult(True, "Usage: /profile load <name>")
                cfg = profiles.get(name)
                if not cfg:
                    return CommandResult(True, f"Profile not found: {name}")

                model = str(cfg.get("model", self.llm.model))
                if self.llm.model_exists(model):
                    self.llm.set_model(model)
                temp = float(cfg.get("temperature", self.llm.temperature))
                self.llm.temperature = max(0.0, min(2.0, temp))
                max_tokens = int(cfg.get("max_tokens", self.llm.max_tokens))
                self.llm.max_tokens = max(64, min(2048, max_tokens))
                style = str(cfg.get("style", self.conversation.prompts.response_style))
                self.conversation.prompts.set_style(style)
                ctx = int(cfg.get("context", self.conversation.max_context_messages))
                self.conversation.set_max_context_messages(ctx)
                self._cache.clear()
                return CommandResult(True, f"Profile loaded: {name} -> {self.runtime_summary()}")

            return CommandResult(True, "Usage: /profile save <name> | /profile load <name> | /profile list")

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
            self._stats["responses"] += 1
            self._perf["last_ms"] = 1.0
            self._perf["total_ms"] += 1.0
            logger.info("ASSISTANT (cache hit): %s", cached)

            def cached_stream() -> Generator[str, None, None]:
                yield cached

            return None, cached_stream()

        def stream() -> Generator[str, None, None]:
            chunks: list[str] = []
            started = time.perf_counter()
            try:
                for token in self.llm.stream_generate(prompt=prompt, system_prompt=self.conversation.prompts.system_prompt):
                    chunks.append(token)
                    yield token
                full = "".join(chunks)
                elapsed_ms = (time.perf_counter() - started) * 1000.0
                self._stats["responses"] += 1
                self._perf["last_ms"] = elapsed_ms
                self._perf["total_ms"] += elapsed_ms
                self._cache[cache_key] = full
                self.conversation.add_turn(user_input=user_input, assistant_output=full)
                logger.info("ASSISTANT: %s", full)
            except Exception as exc:
                self._stats["errors"] += 1
                logger.exception("LLM streaming error: %s", exc)
                err = f"[ERROR] {exc}"
                yield err

        return None, stream()
