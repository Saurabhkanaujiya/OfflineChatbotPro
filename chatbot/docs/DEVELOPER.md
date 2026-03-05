# Developer Documentation

## Design Notes
- `ChatbotEngine` wires all components
- `ConversationManager` orchestrates intent + plugins + response generation
- `MemoryManager` stores short-term and long-term memory in SQLite
- `KnowledgeBase` provides RAG-style retrieval via embeddings

## Plugin Contract
Each plugin should expose:
- `name`
- `description`
- `can_handle(message: str) -> bool`
- `handle(user_id: str, message: str, memory) -> str`
