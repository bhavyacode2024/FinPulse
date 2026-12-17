"""Retrieval service: builds (and caches) a HybridRetriever over all stored chunks."""

from app.config import get_settings
from app.retrieval.embedder import Embedder, SentenceTransformerEmbedder
from app.retrieval.hybrid import HybridRetriever
from app.schemas.retrieval import RetrievalQuery, RetrievalResponse
from app.services import chunk_store


class RetrievalUnavailableError(Exception):
    """The embedding model / indexes could not be loaded (e.g. model not downloaded, no network)."""


_embedder: Embedder | None = None
_cached: tuple[tuple, HybridRetriever] | None = None  # (corpus fingerprint, retriever)


def get_embedder() -> Embedder:
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformerEmbedder(get_settings().embedding_model)
    return _embedder


def reset_cache() -> None:
    """Drop the cached embedder and indexes (used by tests)."""
    global _embedder, _cached
    _embedder = None
    _cached = None


def _get_retriever() -> HybridRetriever:
    global _cached
    # Rebuild only when the set of stored documents changes.
    fingerprint = tuple((d.document_id, d.num_chunks) for d in chunk_store.list_documents())
    if _cached is None or _cached[0] != fingerprint:
        try:
            retriever = HybridRetriever(chunk_store.get_all_chunks(), get_embedder())
        except Exception as exc:
            raise RetrievalUnavailableError(f"Could not build retrieval indexes: {exc}") from exc
        _cached = (fingerprint, retriever)
    return _cached[1]


def search(request: RetrievalQuery) -> RetrievalResponse:
    return _get_retriever().retrieve(request)
