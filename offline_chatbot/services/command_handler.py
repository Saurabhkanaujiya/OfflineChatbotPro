from dataclasses import dataclass

from core.llm_engine import LLMEngine
from core.memory_manager import MemoryManager


@dataclass
class CommandResult:
    handled: bool
    output: str = ""
    exit_chat: bool = False


@dataclass
class CommandHandler:
    memory: MemoryManager
    llm: LLMEngine

    def handle(self, user_input: str) -> CommandResult:
        text = user_input.strip()
        if not text.startswith("/"):
            return CommandResult(handled=False)

        parts = text.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""

        if cmd == "/help":
            return CommandResult(
                True,
                "/help /clear /history /save /load /model <name> /models /ollama-status "
                "/style <mode> /temperature <n> /max-tokens <n> /context <n> /cache [clear] /stats "
                "/profile save|load|list <name> /remember <k>=<v> /recall <k> /facts /exit",
            )
        if cmd == "/clear":
            self.memory.clear_session()
            return CommandResult(True, "Session memory cleared.")
        if cmd == "/history":
            lines = [f"{m['role']}: {m['content']}" for m in self.memory.get_recent(20)]
            return CommandResult(True, "\n".join(lines) if lines else "No history.")
        if cmd == "/save":
            self.memory.save_history()
            return CommandResult(True, "History saved.")
        if cmd == "/load":
            self.memory.load_history()
            return CommandResult(True, "History loaded.")
        if cmd == "/model":
            if not arg:
                return CommandResult(True, f"Current model: {self.llm.model}")
            if not self.llm.model_exists(arg):
                return CommandResult(True, f"Model not found locally: {arg}. Use /models to list available models.")
            self.llm.set_model(arg)
            return CommandResult(True, f"Model set to: {self.llm.model}")
        if cmd == "/models":
            try:
                models = self.llm.list_models()
                return CommandResult(True, "\n".join(models) if models else "No local models found.")
            except Exception as exc:
                return CommandResult(True, f"Could not fetch model list: {exc}")
        if cmd == "/ollama-status":
            ok, message = self.llm.health_check()
            prefix = "OK" if ok else "ERROR"
            return CommandResult(True, f"[{prefix}] {message}")
        if cmd == "/remember":
            if "=" not in arg:
                return CommandResult(True, "Usage: /remember key=value")
            k, v = arg.split("=", 1)
            self.memory.store_fact(k, v)
            return CommandResult(True, f"Stored fact: {k.strip()} = {v.strip()}")
        if cmd == "/recall":
            if not arg:
                return CommandResult(True, "Usage: /recall key")
            val = self.memory.get_fact(arg)
            return CommandResult(True, val if val is not None else "No fact found.")
        if cmd == "/facts":
            rows = self.memory.all_facts()
            return CommandResult(True, "\n".join([f"{k} = {v}" for k, v in rows]) if rows else "No facts stored.")
        if cmd == "/exit":
            self.memory.save_history()
            return CommandResult(True, "Goodbye! History saved.", exit_chat=True)

        return CommandResult(True, "Unknown command. Use /help.")
