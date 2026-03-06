import json
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, simpledialog, ttk
from tkinter.scrolledtext import ScrolledText

from services.chatbot_service import ChatbotService


class DesktopGUI:
    def __init__(self, service: ChatbotService) -> None:
        self.service = service
        self.root = tk.Tk()
        self.root.title("Offline Chatbot Pro")
        self.root.geometry("1120x720")
        self.root.minsize(980, 620)
        self.root.configure(bg="#0f172a")

        self.is_busy = False
        self.stop_requested = False
        self.sessions_dir = Path("memory/sessions")
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        self.settings_file = Path("memory/gui_settings.json")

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
        ttk.Button(top, text="Clear Cache", style="Top.TButton", command=self.clear_cache).pack(side="left", padx=6, pady=8)
        ttk.Button(top, text="Settings", style="Top.TButton", command=self.open_settings).pack(side="left", padx=6, pady=8)

        ttk.Button(top, text="Stop", style="Top.TButton", command=self.stop_generation).pack(side="left", padx=6, pady=8)

        ttk.Label(top, text="Model:", style="Status.TLabel").pack(side="left", padx=(18, 4))
        self.model_var = tk.StringVar(value=self.service.llm.model)
        self.model_combo = ttk.Combobox(top, textvariable=self.model_var, state="readonly", width=22)
        self.model_combo.pack(side="left", padx=(0, 6), pady=8)
        self.model_combo.bind("<<ComboboxSelected>>", self.change_model)
        ttk.Button(top, text="Reload Models", style="Top.TButton", command=self.reload_models).pack(side="left", padx=6, pady=8)

        ttk.Label(top, textvariable=self.runtime_var, style="Status.TLabel").pack(side="right", padx=12)

        body = tk.PanedWindow(self.root, sashwidth=6, bg="#0f172a")
        body.pack(fill="both", expand=True, padx=10, pady=(8, 6))

        # Left sidebar: sessions
        left = tk.Frame(body, bg="#111827", width=260)
        body.add(left, minsize=220)

        tk.Label(left, text="Sessions", bg="#111827", fg="#d1d5db", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=10, pady=(10, 6))

        self.session_list = tk.Listbox(
            left,
            bg="#0b1220",
            fg="#e5e7eb",
            selectbackground="#374151",
            relief="flat",
            font=("Segoe UI", 10),
            activestyle="none",
        )
        self.session_list.pack(fill="both", expand=True, padx=10, pady=(0, 8))

        session_btns = tk.Frame(left, bg="#111827")
        session_btns.pack(fill="x", padx=10, pady=(0, 10))
        ttk.Button(session_btns, text="New Session", command=self.new_session).pack(side="left", padx=(0, 6))
        ttk.Button(session_btns, text="Load Session", command=self.load_selected_session).pack(side="left", padx=(0, 6))
        ttk.Button(session_btns, text="Save As", command=self.save_as_session).pack(side="left")

        # Right: chat area
        right = tk.Frame(body, bg="#0f172a")
        body.add(right)

        self.chat = ScrolledText(
            right,
            state="disabled",
            wrap="word",
            bg="#0b1220",
            fg="#e5e7eb",
            insertbackground="#f9fafb",
            font=("Consolas", 11),
            padx=12,
            pady=10,
        )
        self.chat.pack(fill="both", expand=True)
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
        self.reload_models()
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
        history = self.service.commands.memory.get_recent(120)
        if not history:
            messagebox.showinfo("History", "No history found.")
            return
        win = tk.Toplevel(self.root)
        win.title("Conversation History")
        win.geometry("840x520")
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

    def clear_cache(self) -> None:
        self.service.clear_cache()
        self.status_var.set("Cache cleared")

    def _load_gui_settings(self) -> dict:
        if not self.settings_file.exists():
            return {}
        try:
            data = json.loads(self.settings_file.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def _save_gui_settings(self, data: dict) -> None:
        self.settings_file.parent.mkdir(parents=True, exist_ok=True)
        self.settings_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def open_settings(self) -> None:
        cfg = self._load_gui_settings()

        win = tk.Toplevel(self.root)
        win.title("Settings")
        win.geometry("720x560")
        win.configure(bg="#111827")
        win.grab_set()

        notebook = ttk.Notebook(win)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        general_tab = tk.Frame(notebook, bg="#111827")
        model_tab = tk.Frame(notebook, bg="#111827")
        memory_tab = tk.Frame(notebook, bg="#111827")
        security_tab = tk.Frame(notebook, bg="#111827")
        advanced_tab = tk.Frame(notebook, bg="#111827")

        notebook.add(general_tab, text="General")
        notebook.add(model_tab, text="Model")
        notebook.add(memory_tab, text="Memory")
        notebook.add(security_tab, text="Security")
        notebook.add(advanced_tab, text="Advanced")

        def add_row(parent, label: str, row: int):
            tk.Label(parent, text=label, bg="#111827", fg="#d1d5db", font=("Segoe UI", 10)).grid(
                row=row, column=0, sticky="w", padx=14, pady=8
            )

        # General
        add_row(general_tab, "Response Style", 0)
        style_var = tk.StringVar(value=str(cfg.get("style", self.service.conversation.prompts.response_style)))
        ttk.Combobox(general_tab, textvariable=style_var, values=["concise", "balanced", "detailed"], width=42, state="readonly").grid(
            row=0, column=1, sticky="ew", padx=8
        )

        add_row(general_tab, "System Prompt", 1)
        prompt_box = tk.Text(general_tab, height=12, width=55)
        prompt_box.grid(row=1, column=1, sticky="nsew", padx=8)
        prompt_box.insert("1.0", str(cfg.get("system_prompt", self.service.conversation.prompts.system_prompt)))
        general_tab.grid_columnconfigure(1, weight=1)
        general_tab.grid_rowconfigure(1, weight=1)

        # Model
        add_row(model_tab, "Ollama Base URL", 0)
        base_url_var = tk.StringVar(value=str(cfg.get("ollama_base_url", self.service.llm.base_url)))
        tk.Entry(model_tab, textvariable=base_url_var, width=45).grid(row=0, column=1, sticky="ew", padx=8)

        add_row(model_tab, "Model", 1)
        model_var = tk.StringVar(value=str(cfg.get("model", self.service.llm.model)))
        model_entry = ttk.Combobox(model_tab, textvariable=model_var, width=43)
        model_entry.grid(row=1, column=1, sticky="ew", padx=8)
        try:
            model_entry["values"] = self.service.llm.list_models()
        except Exception:
            pass

        add_row(model_tab, "Temperature (0.0 - 2.0)", 2)
        temp_var = tk.StringVar(value=str(cfg.get("temperature", self.service.llm.temperature)))
        tk.Entry(model_tab, textvariable=temp_var, width=45).grid(row=2, column=1, sticky="ew", padx=8)

        add_row(model_tab, "Max Tokens (64 - 2048)", 3)
        max_tokens_var = tk.StringVar(value=str(cfg.get("max_tokens", self.service.llm.max_tokens)))
        tk.Entry(model_tab, textvariable=max_tokens_var, width=45).grid(row=3, column=1, sticky="ew", padx=8)
        model_tab.grid_columnconfigure(1, weight=1)

        # Memory
        add_row(memory_tab, "Context Window (2 - 50)", 0)
        ctx_var = tk.StringVar(value=str(cfg.get("context", self.service.conversation.max_context_messages)))
        tk.Entry(memory_tab, textvariable=ctx_var, width=45).grid(row=0, column=1, sticky="ew", padx=8)

        add_row(memory_tab, "Session Store Folder", 1)
        tk.Label(memory_tab, text=str(self.sessions_dir), bg="#111827", fg="#9ca3af").grid(row=1, column=1, sticky="w", padx=8)

        add_row(memory_tab, "Main History File", 2)
        tk.Label(memory_tab, text=str(self.service.commands.memory.history_file), bg="#111827", fg="#9ca3af").grid(
            row=2, column=1, sticky="w", padx=8
        )
        memory_tab.grid_columnconfigure(1, weight=1)

        # Security
        add_row(security_tab, "API Key (optional)", 0)
        api_var = tk.StringVar(value=str(cfg.get("api_key", "")))
        tk.Entry(security_tab, textvariable=api_var, width=45, show="*").grid(row=0, column=1, sticky="ew", padx=8)

        add_row(security_tab, "Note", 1)
        tk.Label(
            security_tab,
            text="API key is saved locally in memory/gui_settings.json",
            bg="#111827",
            fg="#9ca3af",
        ).grid(row=1, column=1, sticky="w", padx=8)
        security_tab.grid_columnconfigure(1, weight=1)

        # Advanced
        add_row(advanced_tab, "Runtime Summary", 0)
        runtime_label = tk.Label(advanced_tab, text=self.service.runtime_summary(), bg="#111827", fg="#93c5fd")
        runtime_label.grid(row=0, column=1, sticky="w", padx=8)

        add_row(advanced_tab, "Actions", 1)
        action_bar = tk.Frame(advanced_tab, bg="#111827")
        action_bar.grid(row=1, column=1, sticky="w", padx=8)
        ttk.Button(action_bar, text="Clear Cache", command=self.clear_cache).pack(side="left", padx=(0, 6))
        ttk.Button(action_bar, text="Refresh Status", command=self.refresh_status).pack(side="left")
        advanced_tab.grid_columnconfigure(1, weight=1)

        button_bar = tk.Frame(win, bg="#111827")
        button_bar.pack(fill="x", padx=12, pady=(0, 12))

        def save_apply() -> None:
            try:
                new_temp = float(temp_var.get().strip())
                if new_temp < 0.0 or new_temp > 2.0:
                    raise ValueError("Temperature out of range")

                new_ctx = int(ctx_var.get().strip())
                if new_ctx < 2 or new_ctx > 50:
                    raise ValueError("Context out of range")

                new_style = style_var.get().strip().lower()
                if new_style not in {"concise", "balanced", "detailed"}:
                    raise ValueError("Invalid style")

                new_model = model_var.get().strip()
                if new_model and self.service.llm.model_exists(new_model):
                    self.service.llm.set_model(new_model)
                elif new_model:
                    messagebox.showwarning("Settings", f"Model not found locally: {new_model}")

                self.service.llm.base_url = base_url_var.get().strip()
                self.service.llm.temperature = new_temp
                self.service.conversation.set_max_context_messages(new_ctx)
                self.service.conversation.prompts.set_style(new_style)
                self.service.conversation.prompts.system_prompt = prompt_box.get("1.0", "end").strip()
                self.service.clear_cache()

                save_data = {
                    "ollama_base_url": self.service.llm.base_url,
                    "model": self.service.llm.model,
                    "temperature": self.service.llm.temperature,
                    "context": self.service.conversation.max_context_messages,
                    "style": self.service.conversation.prompts.response_style,
                    "api_key": api_var.get().strip(),
                    "system_prompt": self.service.conversation.prompts.system_prompt,
                }
                self._save_gui_settings(save_data)

                self.runtime_var.set(self.service.runtime_summary())
                self.status_var.set("Settings saved and applied")
                self.reload_models()
                win.destroy()
            except Exception as exc:
                messagebox.showerror("Settings Error", str(exc))

        ttk.Button(button_bar, text="Save & Apply", command=save_apply).pack(side="right")
        ttk.Button(button_bar, text="Cancel", command=win.destroy).pack(side="right", padx=(0, 8))

    def stop_generation(self) -> None:
        if self.is_busy:
            self.stop_requested = True
            self.status_var.set("Stopping generation...")

    def reload_models(self) -> None:
        try:
            models = self.service.llm.list_models()
            self.model_combo["values"] = models
            if self.service.llm.model in models:
                self.model_var.set(self.service.llm.model)
            elif models:
                self.model_var.set(models[0])
        except Exception as exc:
            self.status_var.set(f"Model load error: {exc}")

    def change_model(self, _event=None) -> None:
        selected = self.model_var.get().strip()
        if not selected:
            return
        if not self.service.llm.model_exists(selected):
            messagebox.showwarning("Model", f"Model not available: {selected}")
            return
        self.service.llm.set_model(selected)
        self.service.clear_cache()
        self.runtime_var.set(self.service.runtime_summary())
        self.status_var.set(f"Model changed to {selected}")

    def _session_files(self) -> list[Path]:
        return sorted(self.sessions_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)

    def reload_session_list(self) -> None:
        self.session_list.delete(0, "end")
        for p in self._session_files():
            self.session_list.insert("end", p.name)

    def new_session(self) -> None:
        self.new_chat()
        self.status_var.set("New session created")

    def save_as_session(self) -> None:
        name = simpledialog.askstring("Save Session", "Session name:", parent=self.root)
        if not name:
            return
        safe = "".join(ch for ch in name if ch.isalnum() or ch in ("-", "_", " ")).strip().replace(" ", "_")
        if not safe:
            messagebox.showwarning("Save Session", "Invalid session name")
            return
        dest = self.sessions_dir / f"{safe}.json"
        self.service.commands.memory.save_history()
        src = self.service.commands.memory.history_file
        dest.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        self.reload_session_list()
        self.status_var.set(f"Session saved: {dest.name}")

    def load_selected_session(self) -> None:
        sel = self.session_list.curselection()
        if not sel:
            messagebox.showinfo("Load Session", "Select a session from the list.")
            return
        filename = self.session_list.get(sel[0])
        src = self.sessions_dir / filename
        if not src.exists():
            return
        self.service.commands.memory.history_file.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        self.service.commands.memory.load_history()
        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")
        for item in self.service.commands.memory.get_recent(300):
            tag = "user" if item["role"] == "user" else "ai"
            self._append_line(f"{item['role'].capitalize()}: {item['content']}", tag)
        self.status_var.set(f"Loaded session: {filename}")

    def send(self) -> None:
        if self.is_busy:
            return
        user_input = self.entry.get().strip()
        if not user_input:
            return

        self.entry.delete(0, "end")
        self._append_line(f"User: {user_input}", "user")
        self._set_busy(True)
        self.stop_requested = False

        def worker() -> None:
            try:
                cmd_result, stream = self.service.handle(user_input)
                if cmd_result is not None:
                    self.root.after(0, lambda: self._append_line(f"AI: {cmd_result.output}", "ai"))
                    return

                self.root.after(0, self._append_ai_prefix)
                assert stream is not None
                for token in stream:
                    if self.stop_requested:
                        self.root.after(0, lambda: self._append_line("[Stopped by user]", "system"))
                        break
                    self.root.after(0, lambda t=token: self._append_ai_token(t))
                self.root.after(0, self._finish_ai_line)
            finally:
                self.root.after(0, lambda: self.runtime_var.set(self.service.runtime_summary()))
                self.root.after(0, lambda: self._set_busy(False))

        threading.Thread(target=worker, daemon=True).start()

    def _apply_saved_settings(self) -> None:
        cfg = self._load_gui_settings()
        if not cfg:
            return
        try:
            base = str(cfg.get("ollama_base_url", "")).strip()
            if base:
                self.service.llm.base_url = base

            model = str(cfg.get("model", "")).strip()
            if model and self.service.llm.model_exists(model):
                self.service.llm.set_model(model)

            temp = float(cfg.get("temperature", self.service.llm.temperature))
            self.service.llm.temperature = max(0.0, min(2.0, temp))

            ctx = int(cfg.get("context", self.service.conversation.max_context_messages))
            self.service.conversation.set_max_context_messages(ctx)

            style = str(cfg.get("style", self.service.conversation.prompts.response_style))
            self.service.conversation.prompts.set_style(style)

            prompt = str(cfg.get("system_prompt", "")).strip()
            if prompt:
                self.service.conversation.prompts.system_prompt = prompt
        except Exception:
            pass

    def run(self) -> None:
        self._apply_saved_settings()
        self._append_line("Offline Chatbot GUI started. Use /help for commands.", "system")
        self.reload_session_list()
        self.refresh_status()
        self.root.mainloop()
