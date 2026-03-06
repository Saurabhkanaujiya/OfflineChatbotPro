# Offline Chatbot (Python + Ollama)

A production-style, fully local/offline AI assistant framework using Ollama.

## 1) Folder Structure

```text
offline_chatbot/
├── main.py
├── config/
│   └── settings.py
├── core/
│   ├── llm_engine.py
│   ├── conversation_manager.py
│   ├── memory_manager.py
│   └── prompt_manager.py
├── services/
│   ├── chatbot_service.py
│   └── command_handler.py
├── ui/
│   ├── cli_interface.py
│   └── desktop_gui.py
├── utils/
│   ├── logger.py
│   └── helpers.py
├── memory/
│   └── chat_history.json
├── requirements.txt
└── README.md
```

## 2) Setup Instructions

### Install Python deps
```bash
pip install -r requirements.txt
```

### Install Ollama (local)
- Install Ollama from official installer.
- Confirm version: `ollama --version` (target: 0.17.4)

### Pull a model
```bash
ollama pull llama3
# or
ollama pull mistral
ollama pull phi
```

### Run Ollama locally
```bash
ollama run llama3
```

## 3) Run Chatbot

From `offline_chatbot` directory:
```bash
python main.py
```
Choose `cli` or `gui` mode.

Startup now auto-prefers faster local models when available (`phi3`/`phi`/`mistral` > `llama3` > `llama2`).

## 4) Commands
- `/help`
- `/clear`
- `/history`
- `/save`
- `/load`
- `/model <name>`
- `/models`
- `/ollama-status`
- `/style concise|balanced|detailed`
- `/temperature <0.0-2.0>`
- `/context <2-50>`
- `/cache` or `/cache clear`
- `/stats` (messages, errors, cache hits, latency)
- `/profile save <name>`
- `/profile load <name>`
- `/profile list`
- `/remember key=value`
- `/recall <key>`
- `/facts`
- `/exit`

## 5) Features Implemented
- Modular architecture with separation of concerns
- Local Ollama integration via `http://127.0.0.1:11434/api/generate`
- Streaming token responses
- Dynamic prompt manager (system prompt + history + user input)
- Short-term memory (session) + persistent JSON history
- Offline long-term fact memory (SQLite)
- Context truncation (`max_context_messages`)
- Basic response caching
- Professional GUI with toolbar buttons (New Chat, Refresh, History, Save, Load, Models, Clear Cache, Settings, Stop)
- Real-time streaming display in GUI (token-by-token rendering)
- Settings dialog for runtime configuration (model, URL, temperature, context, style, API key placeholder, system prompt)
- Threaded generation worker for responsive UI
- Logging for user/assistant/errors (`memory/chatbot.log`)
- Offline safety: Ollama URL restricted to localhost/127.0.0.1

## 6) Example Usage

```text
User: hello
AI: Hi! How can I help?

User: /remember favorite_language=python
AI: Stored fact: favorite_language = python

User: /recall favorite_language
AI: python
```

## 7) Architecture Summary

- **core/**: LLM, prompts, memory, conversation logic
- **services/**: command routing + orchestration
- **ui/**: CLI and desktop GUI interfaces
- **utils/**: helpers and logging
- **memory/**: local persistence files

This project is designed to be beginner-friendly while maintaining professional architecture patterns (type hints, modular classes, PEP8-friendly layout, extensibility).
