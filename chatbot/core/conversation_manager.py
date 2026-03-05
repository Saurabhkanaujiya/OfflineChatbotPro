from dataclasses import dataclass

from core.intent_detector import IntentDetector
from core.memory_manager import MemoryManager
from core.response_generator import ResponseGenerator
from plugins.custom_plugin_loader import PluginLoader
from utils.helpers import sanitize_input


@dataclass
class ConversationManager:
    memory: MemoryManager
    intent_detector: IntentDetector
    response_generator: ResponseGenerator
    plugins: PluginLoader

    def handle_message(self, user_id: str, message: str) -> str:
        clean = sanitize_input(message)
        self.memory.add_message(user_id, "user", clean)
        intent = self.intent_detector.detect(clean)

        plugin = self.plugins.match(clean)
        if plugin:
            response = plugin.handle(user_id=user_id, message=clean, memory=self.memory)
        else:
            response = self.response_generator.generate(user_id=user_id, message=clean, intent=intent)

        self.memory.add_message(user_id, "assistant", response)
        return response
