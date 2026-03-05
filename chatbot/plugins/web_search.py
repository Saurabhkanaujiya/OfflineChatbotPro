from dataclasses import dataclass

import requests


@dataclass
class WebSearchPlugin:
    name: str = "web_search"
    description: str = "Simple web search"

    def can_handle(self, message: str) -> bool:
        return message.lower().startswith("search ")

    def handle(self, user_id: str, message: str, memory) -> str:
        query = message[len("search "):].strip()
        try:
            res = requests.get("https://api.duckduckgo.com/", params={"q": query, "format": "json", "no_html": 1}, timeout=10)
            res.raise_for_status()
            data = res.json()
            return f"Search: {query}\n{data.get('AbstractText') or 'No instant result.'}"
        except Exception as exc:
            return f"Web search error: {exc}"
