from dataclasses import dataclass, field
from typing import Protocol

from plugins.calculator import CalculatorPlugin
from plugins.system_control import SystemControlPlugin
from plugins.web_search import WebSearchPlugin


class PluginBase(Protocol):
    name: str
    description: str

    def can_handle(self, message: str) -> bool: ...
    def handle(self, user_id: str, message: str, memory) -> str: ...


@dataclass
class PluginLoader:
    plugins: list[PluginBase] = field(default_factory=list)

    @classmethod
    def default(cls) -> "PluginLoader":
        return cls(plugins=[CalculatorPlugin(), WebSearchPlugin(), SystemControlPlugin()])

    def match(self, message: str):
        for plugin in self.plugins:
            if plugin.can_handle(message):
                return plugin
        return None
