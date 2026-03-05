import asyncio
import json
from dataclasses import dataclass
from typing import AsyncGenerator, Generator
from urllib.parse import urlparse

import httpx
from httpx import HTTPStatusError


@dataclass
class LLMEngine:
    base_url: str
    model: str
    temperature: float
    timeout_seconds: int

    def _validate_local_url(self) -> None:
        parsed = urlparse(self.base_url)
        host = (parsed.hostname or "").lower()
        if host not in {"127.0.0.1", "localhost"}:
            raise ValueError("Security: ollama_base_url must be localhost/127.0.0.1 for offline mode.")

    def set_model(self, model: str) -> None:
        self.model = model.strip()

    def stream_generate(self, prompt: str, system_prompt: str) -> Generator[str, None, None]:
        self._validate_local_url()
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system_prompt,
            "temperature": self.temperature,
            "stream": True,
        }

        with httpx.Client(timeout=self.timeout_seconds) as client:
            try:
                with client.stream("POST", url, json=payload) as response:
                    response.raise_for_status()
                    for line in response.iter_lines():
                        if not line:
                            continue
                        obj = json.loads(line)
                        token = obj.get("response", "")
                        if token:
                            yield token
                        if obj.get("done"):
                            break
            except HTTPStatusError as exc:
                if exc.response.status_code == 404:
                    raise RuntimeError(
                        f"Model '{self.model}' not found in Ollama. Pull it first: ollama pull {self.model}"
                    ) from exc
                raise

    async def astream_generate(self, prompt: str, system_prompt: str) -> AsyncGenerator[str, None]:
        self._validate_local_url()
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system_prompt,
            "temperature": self.temperature,
            "stream": True,
        }

        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            try:
                async with client.stream("POST", url, json=payload) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if not line:
                            continue
                        obj = json.loads(line)
                        token = obj.get("response", "")
                        if token:
                            yield token
                        if obj.get("done"):
                            break
            except HTTPStatusError as exc:
                if exc.response.status_code == 404:
                    raise RuntimeError(
                        f"Model '{self.model}' not found in Ollama. Pull it first: ollama pull {self.model}"
                    ) from exc
                raise

    def generate_full(self, prompt: str, system_prompt: str) -> str:
        return "".join(self.stream_generate(prompt=prompt, system_prompt=system_prompt))

    async def agenerate_full(self, prompt: str, system_prompt: str) -> str:
        chunks = []
        async for token in self.astream_generate(prompt=prompt, system_prompt=system_prompt):
            chunks.append(token)
        return "".join(chunks)
