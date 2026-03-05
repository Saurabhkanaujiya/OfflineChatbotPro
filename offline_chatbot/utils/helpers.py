from datetime import datetime


def now_ts() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def truncate_text(text: str, max_len: int = 1200) -> str:
    return text if len(text) <= max_len else text[:max_len] + "..."
