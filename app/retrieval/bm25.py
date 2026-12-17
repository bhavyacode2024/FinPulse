"""BM25 lexical retriever (rank-bm25, Okapi variant).

Good at exact financial terminology: "CET1", "Tier 1 capital", "CVaR", "10-K".
"""

import re

import numpy as np
from rank_bm25 import BM25Okapi

# Keeps numbers like "1,000.0" and hyphenated terms like "10-k" / "mark-to-market" as single tokens.
_TOKEN = re.compile(r"[a-z0-9]+(?:[.,\-][a-z0-9]+)*")

# Small stoplist of filler words. Negations ("not", "no") are deliberately kept.
_STOPWORDS = frozenset(
    "a an the of and or to in on at for is are was were be been by that this these those "
    "with as it its from which will would can could may than their our we has have had".split()
)


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in _STOPWORDS]


class BM25Retriever:
    def __init__(self, texts: list[str]):
        self._bm25 = BM25Okapi([tokenize(t) for t in texts]) if texts else None
        self._size = len(texts)

    def score_all(self, query: str) -> np.ndarray:
        """BM25 score for every chunk (index-aligned with the texts given at build time)."""
        if self._bm25 is None:
            return np.zeros(0)
        tokens = tokenize(query)
        if not tokens:
            return np.zeros(self._size)
        return np.asarray(self._bm25.get_scores(tokens), dtype=float)

    def search(self, query: str, k: int, allowed: np.ndarray) -> list[tuple[int, float]]:
        """Top-k (chunk_index, score) among allowed chunks. Zero-score chunks are not matches."""
        scores = self.score_all(query)
        if scores.size == 0:
            return []
        scores = np.where(allowed, scores, -np.inf)
        order = np.argsort(-scores, kind="stable")[:k]
        return [(int(i), float(scores[i])) for i in order if np.isfinite(scores[i]) and scores[i] > 0]
