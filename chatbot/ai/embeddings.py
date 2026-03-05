from dataclasses import dataclass

import numpy as np
from sentence_transformers import SentenceTransformer

from config import settings


@dataclass
class EmbeddingModel:
    model_name: str = settings.embedding_model

    def __post_init__(self) -> None:
        self.model = SentenceTransformer(self.model_name)

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        return np.array(self.model.encode(texts, normalize_embeddings=True))

    def embed_query(self, query: str) -> np.ndarray:
        return np.array(self.model.encode([query], normalize_embeddings=True))[0]
