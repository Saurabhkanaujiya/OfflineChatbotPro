from rich.console import Console
from rich.text import Text

from services.chatbot_service import ChatbotService
from utils.helpers import now_ts


class CLIInterface:
    def __init__(self, service: ChatbotService) -> None:
        self.service = service
        self.console = Console()

    def run(self) -> None:
        self.console.print("[bold green]Offline Chatbot[/bold green] started. Type /help for commands.")
        self.console.print(f"[dim]{self.service.runtime_summary()}[/dim]")

        while True:
            try:
                user_input = self.console.input("[bold cyan]User[/bold cyan]: ").strip()
            except EOFError:
                self.service.commands.memory.save_history()
                self.console.print("\n[yellow]Input closed. Exiting (history saved).[/yellow]")
                break
            if not user_input:
                continue

            cmd_result, stream = self.service.handle(user_input)

            if cmd_result is not None:
                self.console.print(f"[yellow]{cmd_result.output}[/yellow]")
                if cmd_result.exit_chat:
                    break
                continue

            self.console.print(Text(f"[{now_ts()}] AI: ", style="bold magenta"), end="")
            full = ""
            assert stream is not None
            for token in stream:
                full += token
                self.console.print(token, end="")
            self.console.print("")
