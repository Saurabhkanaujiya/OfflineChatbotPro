from dataclasses import dataclass


@dataclass
class PromptManager:
    system_prompt: str

    def build(self, history: list[dict[str, str]], user_input: str, facts: list[tuple[str, str]] | None = None) -> str:
        lines: list[str] = [f"System: {self.system_prompt}"]

        lines.append(
            "System: Response rules -> be accurate, concise by default, use bullet points for steps, "
            "ask one clarifying question only when needed, and avoid unnecessary filler."
        )

        if facts:
            lines.append("System: Known user facts (local memory):")
            for k, v in facts[:20]:
                lines.append(f"- {k}: {v}")

        lines.append("")
        for msg in history:
            role = msg.get("role", "user").capitalize()
            content = msg.get("content", "")
            lines.append(f"{role}: {content}")

        lines.append(f"User: {user_input}")
        lines.append("Assistant:")
        return "\n".join(lines)
