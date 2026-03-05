"""
Mini Chatbot (Beginner Python Project)
Run: python mini_chatbot.py
"""

import random
from datetime import datetime


BOT_NAME = "MiniBot"


def normalize(text: str) -> str:
    return text.strip().lower()


def get_time_text() -> str:
    return datetime.now().strftime("%I:%M %p")


def respond(user_text: str) -> str:
    msg = normalize(user_text)

    greetings = ["hi", "hello", "hey", "namaste"]
    if msg in greetings:
        return random.choice([
            "Hey!",
            "Hello there!",
            "Hi! Nice to chat with you.",
        ])

    if "name" in msg:
        return f"I am {BOT_NAME}, your Python mini chatbot."

    if "time" in msg:
        return f"Current time is {get_time_text()}."

    if "joke" in msg or "funny" in msg:
        return random.choice([
            "Why did the Python go to school? To improve its 'class'!",
            "I told my code to be clean. It removed all my comments.",
            "Debugging: being the detective in a crime movie where you are also the culprit.",
        ])

    if msg in ["bye", "exit", "quit"]:
        return "Goodbye!"

    return "I am still learning. Try saying: hi, tell me a joke, what is your name, what is the time, or bye."


def main() -> None:
    print(f"{BOT_NAME}: Hello! Type 'bye' to exit.")

    while True:
        user_text = input("You: ")
        bot_reply = respond(user_text)
        print(f"{BOT_NAME}: {bot_reply}")

        if normalize(user_text) in ["bye", "exit", "quit"]:
            break


if __name__ == "__main__":
    main()
