"""Dense vector search using FAISS and sentence embeddings."""

from app.retrieval.embedder import Embedder
from app.retrieval.vector_index import FaissVectorIndex

__all__ = [
    "Embedder",
    "FaissVectorIndex",
]
