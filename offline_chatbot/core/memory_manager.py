import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class MemoryManager:
    history_file: Path
    sqlite_file: Path
    _session_messages: list[dict[str, str]] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        self.sqlite_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.history_file.exists():
            self.history_file.write_text("[]\n", encoding="utf-8")
        self._init_sqlite()
        self.load_history()

    def _init_sqlite(self) -> None:
        with sqlite3.connect(self.sqlite_file) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS facts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE NOT NULL,
                    value TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def append_message(self, role: str, content: str) -> None:
        self._session_messages.append({"role": role, "content": content})

    def get_recent(self, max_items: int) -> list[dict[str, str]]:
        return self._session_messages[-max_items:]

    def clear_session(self) -> None:
        self._session_messages.clear()

    def save_history(self) -> None:
        self.history_file.write_text(
            json.dumps(self._session_messages, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def load_history(self) -> list[dict[str, str]]:
        data: Any = json.loads(self.history_file.read_text(encoding="utf-8"))
        if isinstance(data, list):
            self._session_messages = [
                {"role": str(item.get("role", "user")), "content": str(item.get("content", ""))}
                for item in data
                if isinstance(item, dict)
            ]
        return self._session_messages

    def store_fact(self, key: str, value: str) -> None:
        with sqlite3.connect(self.sqlite_file) as conn:
            conn.execute(
                """
                INSERT INTO facts(key, value) VALUES(?, ?)
                ON CONFLICT(key) DO UPDATE SET value=excluded.value
                """,
                (key.strip().lower(), value.strip()),
            )

    def get_fact(self, key: str) -> str | None:
        with sqlite3.connect(self.sqlite_file) as conn:
            row = conn.execute("SELECT value FROM facts WHERE key=?", (key.strip().lower(),)).fetchone()
        return row[0] if row else None

    def all_facts(self) -> list[tuple[str, str]]:
        with sqlite3.connect(self.sqlite_file) as conn:
            return conn.execute("SELECT key, value FROM facts ORDER BY key ASC").fetchall()
