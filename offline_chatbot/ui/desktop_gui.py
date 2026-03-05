import threading
import tkinter as tk
from tkinter.scrolledtext import ScrolledText

from services.chatbot_service import ChatbotService


class DesktopGUI:
    def __init__(self, service: ChatbotService) -> None:
        self.service = service
        self.root = tk.Tk()
        self.root.title("Offline Chatbot")
        self.root.geometry("800x600")

        self.chat = ScrolledText(self.root, state="disabled", wrap="word")
        self.chat.pack(fill="both", expand=True, padx=8, pady=8)

        bottom = tk.Frame(self.root)
        bottom.pack(fill="x", padx=8, pady=(0, 8))

        self.entry = tk.Entry(bottom)
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda _: self.send())

        send_btn = tk.Button(bottom, text="Send", command=self.send)
        send_btn.pack(side="left", padx=(8, 0))

    def append(self, text: str) -> None:
        self.chat.configure(state="normal")
        self.chat.insert("end", text + "\n")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def send(self) -> None:
        user_input = self.entry.get().strip()
        if not user_input:
            return
        self.entry.delete(0, "end")
        self.append(f"User: {user_input}")

        def worker() -> None:
            cmd_result, stream = self.service.handle(user_input)
            if cmd_result is not None:
                self.root.after(0, lambda: self.append(f"AI: {cmd_result.output}"))
                return

            chunks: list[str] = []
            assert stream is not None
            for token in stream:
                chunks.append(token)
            self.root.after(0, lambda: self.append(f"AI: {''.join(chunks)}"))

        threading.Thread(target=worker, daemon=True).start()

    def run(self) -> None:
        self.append("Offline Chatbot GUI started. Use /help for commands.")
        self.root.mainloop()
