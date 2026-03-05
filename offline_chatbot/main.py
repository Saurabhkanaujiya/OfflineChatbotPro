from pathlib import Path

from config.settings import settings
from core.conversation_manager import ConversationManager
from core.llm_engine import LLMEngine
from core.memory_manager import MemoryManager
from core.prompt_manager import PromptManager
from services.chatbot_service import ChatbotService
from services.command_handler import CommandHandler
from ui.cli_interface import CLIInterface
from ui.desktop_gui import DesktopGUI
from utils.logger import setup_logger


def build_service() -> ChatbotService:
    logger = setup_logger(Path("memory/chatbot.log"))
    logger.info("Starting Offline Chatbot")

    memory = MemoryManager(history_file=settings.memory_file, sqlite_file=settings.sqlite_file)
    prompts = PromptManager(system_prompt=settings.system_prompt)
    conv = ConversationManager(memory=memory, prompts=prompts, max_context_messages=settings.max_context_messages)

    llm = LLMEngine(
        base_url=settings.ollama_base_url,
        model=settings.default_model,
        temperature=settings.temperature,
        timeout_seconds=settings.request_timeout_seconds,
    )
    commands = CommandHandler(memory=memory, llm=llm)
    return ChatbotService(conversation=conv, llm=llm, commands=commands)


def main() -> None:
    service = build_service()
    try:
        mode = input("Select mode (cli/gui) [cli]: ").strip().lower() or "cli"
    except EOFError:
        mode = "cli"

    if mode == "gui":
        DesktopGUI(service).run()
    else:
        CLIInterface(service).run()


if __name__ == "__main__":
    main()
