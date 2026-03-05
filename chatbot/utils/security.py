import re

_BLOCKLIST = [r"rm\s", r"del\s", r"shutdown", r"format", r":\s*\(\)"]


def is_safe_command(command: str, max_len: int = 200) -> bool:
    if len(command) > max_len:
        return False
    lowered = command.lower()
    return not any(re.search(p, lowered) for p in _BLOCKLIST)
