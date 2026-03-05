from dataclasses import dataclass

from core.conversation_manager import ConversationManager
from core.intent_detector import IntentDetector
from core.memory_manager import MemoryManager
from core.response_generator import ResponseGenerator
from plugins.custom_plugin_loader import PluginLoader


@dataclass
class ChatbotEngine:
    memory: MemoryManager
    intent_detector: IntentDetector
    response_generator: ResponseGenerator
    plugins: PluginLoader

    @classmethod
    def build_default(cls) -> "ChatbotEngine":
        memory = MemoryManager()
        detector = IntentDetector()
        plugins = PluginLoader.default()
        responder = ResponseGenerator(memory=memory, plugins=plugins)
        return cls(memory=memory, intent_detector=detector, response_generator=responder, plugins=plugins)

    def process(self, user_id: str, message: str) -> str:
        manager = ConversationManager(
            memory=self.memory,
            intent_detector=self.intent_detector,
            response_generator=self.response_generator,
            plugins=self.plugins,
        )
        return manager.handle_message(user_id=user_id, message=message)
