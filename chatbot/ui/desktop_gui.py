import tkinter as tk
from tkinter.scrolledtext import ScrolledText

from core.chatbot_engine import ChatbotEngine


class ChatGUI:
    def __init__(self) -> None:
        self.bot = ChatbotEngine.build_default()
        self.user_id = "desktop-user"

        self.root = tk.Tk()
        self.root.title("IntelliChat Desktop")
        self.root.geometry("700x500")

        self.chat = ScrolledText(self.root, state="disabled")
        self.chat.pack(fill="both", expand=True, padx=8, pady=8)

        self.entry = tk.Entry(self.root)
        self.entry.pack(fill="x", padx=8, pady=(0, 8))
        self.entry.bind("<Return>", self.send)

    def append(self, line: str) -> None:
        self.chat.configure(state="normal")
        self.chat.insert("end", line + "\n")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def send(self, _event=None) -> None:
        msg = self.entry.get().strip()
        if not msg:
            return
        self.entry.delete(0, "end")
        self.append(f"You> {msg}")
        resp = self.bot.process(user_id=self.user_id, message=msg)
        self.append(f"Bot> {resp}")

    def run(self) -> None:
        self.append("IntelliChat Desktop started.")
        self.root.mainloop()


if __name__ == "__main__":
    ChatGUI().run()
