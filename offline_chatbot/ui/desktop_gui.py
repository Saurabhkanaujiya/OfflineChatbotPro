import threading
import tkinter as tk
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from services.chatbot_service import ChatbotService


class DesktopGUI:
    def __init__(self, service: ChatbotService) -> None:
        self.service = service
        self.root = tk.Tk()
        self.root.title("Offline Chatbot Pro")
        self.root.geometry("980x700")
        self.root.minsize(860, 580)
        self.root.configure(bg="#0f172a")

        self.is_busy = False

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure("Top.TFrame", background="#111827")
        style.configure("Status.TLabel", background="#111827", foreground="#d1d5db", font=("Segoe UI", 10))
        style.configure("Top.TButton", padding=6)

        top = ttk.Frame(self.root, style="Top.TFrame")
        top.pack(fill="x")

        self.status_var = tk.StringVar(value="Ready")
        self.runtime_var = tk.StringVar(value=self.service.runtime_summary())

        ttk.Button(top, text="New Chat", style="Top.TButton", command=self.new_chat).pack(side="left", padx=6, pady=8)
        ttk.Button(top, text="Refresh", style="Top.TButton", command=self.refresh_status).pack(side="left", padx=6, pady=8)
        ttk.Button(top, text="History", style="Top.TButton", command=self.show_history).pack(side="left", padx=6, pady=8)
        ttk.Button(top, text="Save", style="Top.TButton", command=self.save_history).pack(side="left", padx=6, pady=8)
        ttk.Button(top, text="Load", style="Top.TButton", command=self.load_history).pack(side="left", padx=6, pady=8)
        ttk.Button(top, text="Models", style="Top.TButton", command=self.show_models).pack(side="left", padx=6, pady=8)
        ttk.Button(top, text="Clear Cache", style="Top.TButton", command=self.clear_cache).pack(side="left", padx=6, pady=8)

        ttk.Label(top, textvariable=self.runtime_var, style="Status.TLabel").pack(side="right", padx=12)

        self.chat = ScrolledText(
            self.root,
            state="disabled",
            wrap="word",
            bg="#0b1220",
            fg="#e5e7eb",
            insertbackground="#f9fafb",
            font=("Consolas", 11),
            padx=12,
            pady=10,
        )
        self.chat.pack(fill="both", expand=True, padx=10, pady=(8, 6))
        self.chat.tag_config("user", foreground="#93c5fd")
        self.chat.tag_config("ai", foreground="#86efac")
        self.chat.tag_config("system", foreground="#fbbf24")

        bottom = tk.Frame(self.root, bg="#111827")
        bottom.pack(fill="x", padx=10, pady=(0, 10))

        self.entry = tk.Entry(
            bottom,
            bg="#1f2937",
            fg="#f9fafb",
            insertbackground="#f9fafb",
            relief="flat",
            font=("Segoe UI", 11),
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=10, padx=(0, 8))
        self.entry.bind("<Return>", lambda _: self.send())

        self.send_btn = ttk.Button(bottom, text="Send", command=self.send)
        self.send_btn.pack(side="left")

        self.status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            anchor="w",
            bg="#111827",
            fg="#d1d5db",
            font=("Segoe UI", 9),
            padx=10,
            pady=6,
        )
        self.status_bar.pack(fill="x")

    def _set_busy(self, busy: bool) -> None:
        self.is_busy = busy
        state = "disabled" if busy else "normal"
        self.send_btn.configure(state=state)
        self.entry.configure(state=state)
        self.status_var.set("Thinking..." if busy else "Ready")

    def _append_line(self, text: str, tag: str = "system") -> None:
        self.chat.configure(state="normal")
        self.chat.insert("end", text + "\n", tag)
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def _append_ai_prefix(self) -> None:
        self.chat.configure(state="normal")
        self.chat.insert("end", "AI: ", "ai")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def _append_ai_token(self, token: str) -> None:
        self.chat.configure(state="normal")
        self.chat.insert("end", token, "ai")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def _finish_ai_line(self) -> None:
        self.chat.configure(state="normal")
        self.chat.insert("end", "\n", "ai")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def refresh_status(self) -> None:
        ok, msg = self.service.llm.health_check()
        self.runtime_var.set(self.service.runtime_summary())
        self.status_var.set(msg)
        if not ok:
            messagebox.showwarning("Ollama Status", msg)

    def new_chat(self) -> None:
        if self.is_busy:
            return
        self.service.new_chat()
        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")
        self._append_line("Started a new chat session.", "system")
        self.runtime_var.set(self.service.runtime_summary())

    def show_history(self) -> None:
        history = self.service.commands.memory.get_recent(80)
        if not history:
            messagebox.showinfo("History", "No history found.")
            return
        win = tk.Toplevel(self.root)
        win.title("Conversation History")
        win.geometry("800x500")
        box = ScrolledText(win, wrap="word", font=("Consolas", 10))
        box.pack(fill="both", expand=True)
        for item in history:
            box.insert("end", f"{item['role']}: {item['content']}\n\n")
        box.configure(state="disabled")

    def save_history(self) -> None:
        self.service.commands.memory.save_history()
        self.status_var.set("History saved")

    def load_history(self) -> None:
        self.service.commands.memory.load_history()
        self.status_var.set("History loaded")

    def show_models(self) -> None:
        try:
            models = self.service.llm.list_models()
            txt = "\n".join(models) if models else "No local models found."
            messagebox.showinfo("Local Models", txt)
        except Exception as exc:
            messagebox.showerror("Models", str(exc))

    def clear_cache(self) -> None:
        self.service.clear_cache()
        self.status_var.set("Cache cleared")

    def send(self) -> None:
        if self.is_busy:
            return
        user_input = self.entry.get().strip()
        if not user_input:
            return

        self.entry.delete(0, "end")
        self._append_line(f"User: {user_input}", "user")
        self._set_busy(True)

        def worker() -> None:
            try:
                cmd_result, stream = self.service.handle(user_input)
                if cmd_result is not None:
                    self.root.after(0, lambda: self._append_line(f"AI: {cmd_result.output}", "ai"))
                    return

                self.root.after(0, self._append_ai_prefix)
                assert stream is not None
                for token in stream:
                    self.root.after(0, lambda t=token: self._append_ai_token(t))
                self.root.after(0, self._finish_ai_line)
            finally:
                self.root.after(0, lambda: self.runtime_var.set(self.service.runtime_summary()))
                self.root.after(0, lambda: self._set_busy(False))

        threading.Thread(target=worker, daemon=True).start()

    def run(self) -> None:
        self._append_line("Offline Chatbot GUI started. Use /help for commands.", "system")
        self.refresh_status()
        self.root.mainloop()
