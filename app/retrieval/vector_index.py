"""FAISS vector index (exact inner-product search over normalized vectors = cosine similarity).

IndexFlatIP is exact, needs no training and is plenty for a prototype corpus. If the corpus grows
to millions of chunks, swap in an approximate index or Qdrant (which also supports payload filters).
"""

import faiss
import numpy as np

from app.retrieval.embedder import Embedder

# Single-threaded FAISS: a flat index over a prototype-sized corpus is instant, and it avoids
# OpenMP thread contention with torch (see app/retrieval/__init__.py).
faiss.omp_set_num_threads(1)


class FaissVectorIndex:
    def __init__(self, embedder: Embedder, texts: list[str]):
        self._embedder = embedder
        self._index: faiss.IndexFlatIP | None = None
        if texts:
            vectors = embedder.embed(texts)
            self._index = faiss.IndexFlatIP(vectors.shape[1])
            self._index.add(vectors)

    def search(self, query: str, k: int, allowed: np.ndarray) -> list[tuple[int, float]]:
        """Top-k (chunk_index, cosine) among allowed chunks.

        Metadata filtering is applied after an exhaustive search (k = whole index), which is
        exact and cheap for small corpora and guarantees we still return k allowed hits.
        """
        if self._index is None or not allowed.any():
            return []
        query_vec = self._embedder.embed([query])
        scores, ids = self._index.search(query_vec, self._index.ntotal)
        hits = [(int(i), float(s)) for i, s in zip(ids[0], scores[0]) if i >= 0 and allowed[i]]
        return hits[:k]
