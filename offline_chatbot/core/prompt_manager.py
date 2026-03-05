from dataclasses import dataclass


@dataclass
class PromptManager:
    system_prompt: str
    response_style: str = "balanced"

    def _style_rules(self) -> str:
        style = self.response_style.lower().strip()
        if style == "concise":
            return "Keep responses short (3-6 lines), direct, and actionable."
        if style == "detailed":
            return "Give deeper explanations with clear step-by-step structure and examples."
        return "Be accurate, concise by default, and use bullet points for actionable steps."

    def set_style(self, style: str) -> None:
        self.response_style = style.lower().strip()

    def build(self, history: list[dict[str, str]], user_input: str, facts: list[tuple[str, str]] | None = None) -> str:
        lines: list[str] = [f"System: {self.system_prompt}"]

        lines.append(
            "System: Response rules -> "
            f"{self._style_rules()} Ask one clarifying question only when needed; avoid filler."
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
