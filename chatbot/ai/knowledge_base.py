from dataclasses import dataclass

import numpy as np

from ai.embeddings import EmbeddingModel
from core.memory_manager import MemoryManager


@dataclass
class KnowledgeBase:
    memory: MemoryManager

    def __post_init__(self) -> None:
        self.embedder = EmbeddingModel()

    def retrieve(self, query: str, top_k: int = 3) -> list[str]:
        docs = self.memory.all_knowledge()
        if not docs:
            return []
        texts = [f"{title}\n{body}" for _, title, body in docs]
        dvecs = self.embedder.embed_texts(texts)
        qvec = self.embedder.embed_query(query)
        sims = dvecs @ qvec
        idx = np.argsort(sims)[::-1][:top_k]
        return [texts[i] for i in idx]
