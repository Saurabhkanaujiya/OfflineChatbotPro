# MiniBot v2

A beginner-friendly Python chatbot project, packaged in a clean developer style.

## Features
- Name memory (`my name is <name>`)
- Learn custom Q/A pairs (`learn: question => answer`)
- Persists data in `minibot_memory.json`
- Logs chats to `minibot_chat_history.txt`
- Built-in commands: `help`, `bye`

## Project Structure
- `mini_chatbot.py` → main app
- `run_smoke_test.py` → automated smoke test
- `minibot_memory.json` → created at runtime
- `minibot_chat_history.txt` → created at runtime

## Run
```bash
python mini_chatbot.py
```

## Smoke Test
```bash
python run_smoke_test.py
```

Expected result:
- `SMOKE TEST PASS`

## Notes (Windows)
- This project uses UTF-8 for files.
- Console emoji can fail on some Windows code pages, so responses are ASCII-safe.
