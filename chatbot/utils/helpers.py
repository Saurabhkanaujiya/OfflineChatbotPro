import re


def sanitize_input(text: str) -> str:
    clean = re.sub(r"[\x00-\x1f\x7f]", " ", text)
    return re.sub(r"\s+", " ", clean).strip()
