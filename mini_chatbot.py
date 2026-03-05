"""
MiniBot v2 (Beginner Python Chatbot)

Features:
- Remembers your name
- Stores learned replies (JSON)
- Saves chat history (text log)
- Basic built-in intents (greeting, time, joke, help)

Run:
    python mini_chatbot.py
"""

import json
import random
from datetime import datetime
from pathlib import Path

BOT_NAME = "MiniBot v2"
DATA_FILE = Path("minibot_memory.json")
LOG_FILE = Path("minibot_chat_history.txt")


def normalize(text: str) -> str:
    return text.strip().lower()


def now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")


def get_time_text() -> str:
    return datetime.now().strftime("%I:%M %p")


def load_memory() -> dict:
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {
        "user_name": "",
        "learned": {}
    }


def save_memory(memory: dict) -> None:
    DATA_FILE.write_text(json.dumps(memory, indent=2), encoding="utf-8")


def log_chat(speaker: str, text: str) -> None:
    line = f"[{now_text()}] {speaker}: {text}\n"
    LOG_FILE.write_text(
        LOG_FILE.read_text(encoding="utf-8") + line if LOG_FILE.exists() else line,
        encoding="utf-8"
    )


def try_set_name(msg: str, memory: dict) -> str | None:
    lower = normalize(msg)
    patterns = ["my name is ", "i am "]

    for p in patterns:
        if lower.startswith(p):
            raw_name = msg[len(p):].strip()
            clean_name = raw_name.title()
            if clean_name:
                memory["user_name"] = clean_name
                save_memory(memory)
                return f"Nice to meet you, {clean_name}! I will remember your name."

    return None


def try_learn(msg: str, memory: dict) -> str | None:
    # Format: learn: <question> => <answer>
    lower = normalize(msg)
    if not lower.startswith("learn:"):
        return None

    content = msg[len("learn:"):].strip()
    if "=>" not in content:
        return "Use this format: learn: your question => my answer"

    question, answer = content.split("=>", 1)
    q = normalize(question)
    a = answer.strip()

    if not q or not a:
        return "Please provide both question and answer."

    memory["learned"][q] = a
    save_memory(memory)
    return f"Learned! Next time you ask '{question.strip()}', I can answer."


def respond(user_text: str, memory: dict) -> str:
    msg = normalize(user_text)

    if msg in ["bye", "exit", "quit"]:
        return "Goodbye!"

    if msg in ["help", "commands"]:
        return (
            "Try: hi, what time is it, tell me a joke, what is my name, "
            "my name is <name>, learn: <q> => <a>, bye"
        )

    name_response = try_set_name(user_text, memory)
    if name_response:
        return name_response

    learn_response = try_learn(user_text, memory)
    if learn_response:
        return learn_response

    # learned exact match first
    if msg in memory.get("learned", {}):
        return memory["learned"][msg]

    greetings = ["hi", "hello", "hey", "namaste"]
    if msg in greetings:
        return random.choice(["Hey!", "Hello!", "Hi there!"])

    if "time" in msg:
        return f"Current time is {get_time_text()}."

    if "joke" in msg or "funny" in msg:
        return random.choice([
            "Why do programmers mix up Halloween and Christmas? Because OCT 31 == DEC 25.",
            "I changed my password to 'incorrect'. Now my computer reminds me when I forget.",
            "Debugging is like washing dishes: never-ending, but satisfying.",
        ])

    if "what is my name" in msg or "who am i" in msg:
        user_name = memory.get("user_name", "")
        if user_name:
            return f"Your name is {user_name}."
        return "I don't know your name yet. Say: my name is <your name>"

    if "your name" in msg:
        return f"I am {BOT_NAME}."

    return "I am learning. Type 'help' to see commands."


def main() -> None:
    memory = load_memory()
    user_name = memory.get("user_name", "")

    greeting = f"Hello {user_name}!" if user_name else "Hello!"
    print(f"{BOT_NAME}: {greeting} Type 'help' to see commands, or 'bye' to exit.")

    while True:
        user_text = input("You: ")
        log_chat("You", user_text)

        reply = respond(user_text, memory)
        print(f"{BOT_NAME}: {reply}")
        log_chat(BOT_NAME, reply)

        if normalize(user_text) in ["bye", "exit", "quit"]:
            break


if __name__ == "__main__":
    main()
