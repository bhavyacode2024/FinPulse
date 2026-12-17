"""Hybrid retriever: BM25 + vector search combined with Reciprocal Rank Fusion (RRF).

RRF score of a chunk = sum over retrievers of  weight / (rrf_k + rank_in_that_retriever).
It only uses ranks, so BM25 scores and cosine similarities (different scales) can be
combined without any normalization. Chunks found by both retrievers get boosted.
"""

import numpy as np

from app.retrieval.bm25 import BM25Retriever
from app.retrieval.embedder import Embedder
from app.retrieval.vector_index import FaissVectorIndex
from app.schemas.document import DocumentChunk
from app.schemas.retrieval import (
    RetrievalFilter,
    RetrievalMode,
    RetrievalQuery,
    RetrievalResponse,
    RetrievalResult,
)

RRF_K = 60  # standard constant from the original RRF paper
CANDIDATE_MULTIPLIER = 4  # each retriever contributes top_k * 4 candidates before fusion


def _matches(chunk: DocumentChunk, f: RetrievalFilter) -> bool:
    return (
        (f.document_ids is None or chunk.document_id in f.document_ids)
        and (f.source_filenames is None or chunk.source_filename in f.source_filenames)
        and (f.chunk_types is None or chunk.chunk_type in f.chunk_types)
        and (f.provenance is None or chunk.provenance in f.provenance)
        and (f.min_page is None or chunk.page_number >= f.min_page)
        and (f.max_page is None or chunk.page_number <= f.max_page)
    )


class HybridRetriever:
    def __init__(
        self,
        chunks: list[DocumentChunk],
        embedder: Embedder,
        bm25_weight: float = 1.0,
        vector_weight: float = 1.0,
    ):
        self._chunks = chunks
        texts = [c.text for c in chunks]
        self._bm25 = BM25Retriever(texts)
        self._vectors = FaissVectorIndex(embedder, texts)
        self._bm25_weight = bm25_weight
        self._vector_weight = vector_weight

    def retrieve(self, request: RetrievalQuery) -> RetrievalResponse:
        allowed = np.array([_matches(c, request.filters) for c in self._chunks], dtype=bool)
        pool = request.top_k * CANDIDATE_MULTIPLIER

        bm25_hits = (
            self._bm25.search(request.query, pool, allowed) if request.mode != RetrievalMode.VECTOR else []
        )
        vector_hits = (
            self._vectors.search(request.query, pool, allowed) if request.mode != RetrievalMode.BM25 else []
        )

        # idx -> (score, rank), ranks are 1-based within each retriever
        bm25 = {idx: (score, r) for r, (idx, score) in enumerate(bm25_hits, start=1)}
        vec = {idx: (score, r) for r, (idx, score) in enumerate(vector_hits, start=1)}

        fused: dict[int, float] = {}
        for idx in bm25.keys() | vec.keys():
            if request.mode == RetrievalMode.BM25:
                fused[idx] = bm25[idx][0]
            elif request.mode == RetrievalMode.VECTOR:
                fused[idx] = vec[idx][0]
            else:
                fused[idx] = (
                    self._bm25_weight / (RRF_K + bm25[idx][1]) if idx in bm25 else 0.0
                ) + (self._vector_weight / (RRF_K + vec[idx][1]) if idx in vec else 0.0)

        # Ties broken by original chunk order for deterministic output.
        ordered = sorted(fused, key=lambda i: (-fused[i], i))[: request.top_k]

        results = []
        for rank, idx in enumerate(ordered, start=1):
            chunk = self._chunks[idx]
            results.append(
                RetrievalResult(
                    rank=rank,
                    score=fused[idx],
                    chunk_id=chunk.chunk_id,
                    document_id=chunk.document_id,
                    source_filename=chunk.source_filename,
                    page_number=chunk.page_number,
                    chunk_type=chunk.chunk_type,
                    provenance=chunk.provenance,
                    text=chunk.text,
                    bm25_score=bm25[idx][0] if idx in bm25 else None,
                    bm25_rank=bm25[idx][1] if idx in bm25 else None,
                    vector_score=vec[idx][0] if idx in vec else None,
                    vector_rank=vec[idx][1] if idx in vec else None,
                )
            )

        return RetrievalResponse(
            query=request.query,
            mode=request.mode,
            top_k=request.top_k,
            filters=request.filters,
            candidates_considered=int(allowed.sum()),
            results=results,
        )
