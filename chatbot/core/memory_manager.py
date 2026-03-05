import sqlite3
from dataclasses import dataclass
from pathlib import Path

from config import settings


@dataclass
class MemoryManager:
    db_path: str = settings.sqlite_path

    def __post_init__(self) -> None:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT, role TEXT, content TEXT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP)")
            conn.execute("CREATE TABLE IF NOT EXISTS user_memory (user_id TEXT, key TEXT, value TEXT, PRIMARY KEY(user_id, key))")
            conn.execute("CREATE TABLE IF NOT EXISTS knowledge_docs (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, body TEXT)")

    def add_message(self, user_id: str, role: str, content: str) -> None:
        with self._connect() as conn:
            conn.execute("INSERT INTO messages (user_id, role, content) VALUES (?, ?, ?)", (user_id, role, content))

    def recent_messages(self, user_id: str, limit: int = 8) -> list[tuple[str, str]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT role, content FROM messages WHERE user_id=? ORDER BY id DESC LIMIT ?", (user_id, limit)).fetchall()
        return list(reversed(rows))

    def remember(self, user_id: str, key: str, value: str) -> None:
        with self._connect() as conn:
            conn.execute("INSERT INTO user_memory(user_id, key, value) VALUES (?, ?, ?) ON CONFLICT(user_id, key) DO UPDATE SET value=excluded.value", (user_id, key, value))

    def recall(self, user_id: str, key: str) -> str | None:
        with self._connect() as conn:
            row = conn.execute("SELECT value FROM user_memory WHERE user_id=? AND key=?", (user_id, key)).fetchone()
        return row[0] if row else None

    def add_knowledge(self, title: str, body: str) -> None:
        with self._connect() as conn:
            conn.execute("INSERT INTO knowledge_docs(title, body) VALUES (?, ?)", (title, body))

    def all_knowledge(self) -> list[tuple[int, str, str]]:
        with self._connect() as conn:
            return conn.execute("SELECT id, title, body FROM knowledge_docs").fetchall()
