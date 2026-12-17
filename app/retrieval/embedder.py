"""Embedding models. The retriever depends only on the `Embedder` protocol, so the model
can be swapped (or replaced by a stub in unit tests) without touching retrieval logic.
"""

from typing import Protocol

import numpy as np


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> np.ndarray:
        """Return float32 array (len(texts), dim) with L2-normalized rows."""
        ...


class SentenceTransformerEmbedder:
    """Default embedder. The model is downloaded from Hugging Face on first use, then cached locally."""

    def __init__(self, model_name: str):
        self.model_name = model_name
        self._model = None

    def _load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer  # heavy import, load lazily

            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed(self, texts: list[str]) -> np.ndarray:
        vectors = self._load().encode(
            texts, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False
        )
        return np.ascontiguousarray(vectors, dtype=np.float32)
