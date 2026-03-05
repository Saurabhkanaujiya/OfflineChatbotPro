from dataclasses import dataclass


@dataclass
class IntentDetector:
    def detect(self, message: str) -> str:
        msg = message.lower().strip()
        if msg.startswith("search "):
            return "web_search"
        if msg.startswith("calculate "):
            return "calculator"
        if msg.startswith("run "):
            return "system_control"
        if msg.startswith("remember "):
            return "remember"
        if msg.startswith("recall ") or "what did i tell you" in msg:
            return "recall"
        if any(w in msg for w in ["hi", "hello", "hey"]):
            return "greeting"
        return "chat"
