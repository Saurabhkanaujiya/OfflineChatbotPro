from dataclasses import dataclass


@dataclass
class PromptManager:
    system_prompt: str

    def build(self, history: list[dict[str, str]], user_input: str) -> str:
        lines: list[str] = [f"System: {self.system_prompt}", ""]

        for msg in history:
            role = msg.get("role", "user").capitalize()
            content = msg.get("content", "")
            lines.append(f"{role}: {content}")

        lines.append(f"User: {user_input}")
        lines.append("Assistant:")
        return "\n".join(lines)
