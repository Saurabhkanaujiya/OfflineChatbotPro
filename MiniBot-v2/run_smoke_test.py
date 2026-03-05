"""Smoke tests for MiniBot v2.
Run:
    python run_smoke_test.py
"""

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BOT_FILE = BASE_DIR / "mini_chatbot.py"


def run_bot_with_input(lines: list[str]) -> str:
    payload = "\n".join(lines) + "\n"
    result = subprocess.run(
        [sys.executable, str(BOT_FILE)],
        input=payload,
        text=True,
        capture_output=True,
        cwd=BASE_DIR,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise RuntimeError(f"Bot exited with code {result.returncode}\nSTDERR:\n{result.stderr}")
    return result.stdout


def assert_contains(text: str, expected: str) -> None:
    if expected not in text:
        raise AssertionError(f"Expected '{expected}' in output, but it was missing.\nOutput:\n{text}")


def main() -> None:
    output = run_bot_with_input([
        "help",
        "my name is Dev",
        "what is my name",
        "learn: favorite editor => VS Code",
        "favorite editor",
        "bye",
    ])

    assert_contains(output, "Try: hi")
    assert_contains(output, "Nice to meet you, Dev")
    assert_contains(output, "Your name is Dev")
    assert_contains(output, "Learned! Next time")
    assert_contains(output, "VS Code")
    assert_contains(output, "Goodbye!")

    print("SMOKE TEST PASS")


if __name__ == "__main__":
    main()
