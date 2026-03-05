# IntelliChat

Production-ready chatbot starter with modular architecture.

## Project Structure
```
/chatbot
├── main.py
├── config.py
├── requirements.txt
├── core/
├── ai/
├── plugins/
├── ui/
└── utils/
```

## Install
```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

## Run CLI
```bash
python main.py
```

## Run GUI
```bash
python -m ui.desktop_gui
```

## Run Web API
```bash
uvicorn ui.web_interface:app --reload
```

## Add Plugin
1. Create plugin class with `can_handle()` and `handle()`.
2. Register in `plugins/custom_plugin_loader.py`.
3. Test through CLI.

## Future Upgrades
- Real LLM API adapters
- Vector DB (FAISS/Chroma)
- Authentication + RBAC
- Async task queue + scheduler
- Unit/integration tests and CI/CD
