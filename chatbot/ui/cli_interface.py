from core.chatbot_engine import ChatbotEngine


def run_cli() -> None:
    bot = ChatbotEngine.build_default()
    user_id = "local-cli-user"

    print("IntelliChat CLI started. Type 'exit' to quit.")
    while True:
        msg = input("You> ").strip()
        if msg.lower() in {"exit", "quit"}:
            print("Bye.")
            break

        response = bot.process(user_id=user_id, message=msg)
        print(f"Bot> {response}")
