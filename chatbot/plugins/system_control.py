import shlex
import subprocess
from dataclasses import dataclass

from config import settings
from utils.security import is_safe_command


@dataclass
class SystemControlPlugin:
    name: str = "system_control"
    description: str = "Safe command runner"

    def can_handle(self, message: str) -> bool:
        return message.lower().startswith("run ")

    def handle(self, user_id: str, message: str, memory) -> str:
        if not settings.security.allow_system_commands:
            return "System commands are disabled in config."

        cmd = message[len("run "):].strip()
        if not is_safe_command(cmd, settings.security.max_command_length):
            return "Blocked unsafe command."

        try:
            out = subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=8, shell=False)
            text = (out.stdout or out.stderr).strip()
            return text[:1000] if text else "Command executed."
        except Exception as exc:
            return f"Command error: {exc}"
