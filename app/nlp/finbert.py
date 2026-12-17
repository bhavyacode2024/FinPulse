"""FinBERT Financial-Domain Sentiment Analysis Engine.

Integrates the domain-adapted FinBERT model (Araci, 2019) to classify financial text
into positive, negative, and neutral sentiments with calibrated class probabilities.

Follows the FinPulse architecture:
- Model output is treated as structured evidence rather than standalone decisions.
- Encapsulated behind the SentimentAnalyzer protocol for decoupled testing.
- Preserves full provenance and traceability back to source documents.
"""

from typing import Protocol
import torch
import torch.nn.functional as F

from app.schemas.nlp import (
    FinancialSentimentLabel,
    SentimentAnalysisResult,
    SentimentScores,
)


class FinBertUnavailableError(Exception):
    """Raised when the FinBERT weights/tokenizer cannot be loaded."""


class SentimentAnalyzer(Protocol):
    """Protocol for financial sentiment analyzers."""

    def analyze(self, text: str) -> SentimentAnalysisResult:
        """Classify a single financial text string."""
        ...

    def analyze_batch(self, texts: list[str]) -> list[SentimentAnalysisResult]:
        """Classify multiple financial texts efficiently."""
        ...


class FinBertAnalyzer:
    """Production financial sentiment analyzer powered by FinBERT."""

    def __init__(self, model_name: str = "ProsusAI/finbert", device: str | None = None):
        self.model_name = model_name
        self._device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self._tokenizer = None
        self._model = None
        # Default ProsusAI/finbert class mapping: 0 -> positive, 1 -> negative, 2 -> neutral
        self._index_to_label: dict[int, FinancialSentimentLabel] = {
            0: FinancialSentimentLabel.POSITIVE,
            1: FinancialSentimentLabel.NEGATIVE,
            2: FinancialSentimentLabel.NEUTRAL,
        }

    def _load(self):
        if self._model is None or self._tokenizer is None:
            try:
                from transformers import AutoModelForSequenceClassification, AutoTokenizer

                self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self._model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
                self._model.to(self._device)
                self._model.eval()

                # Align with model config if labels are present in config.id2label
                if hasattr(self._model.config, "id2label") and self._model.config.id2label:
                    raw_id2label = self._model.config.id2label
                    self._index_to_label = {
                        int(idx): FinancialSentimentLabel(label.lower())
                        for idx, label in raw_id2label.items()
                    }
            except Exception as exc:
                raise FinBertUnavailableError(
                    f"Failed to load FinBERT model '{self.model_name}': {exc}"
                ) from exc

    def analyze(self, text: str) -> SentimentAnalysisResult:
        results = self.analyze_batch([text])
        return results[0]

    def analyze_batch(self, texts: list[str]) -> list[SentimentAnalysisResult]:
        if not texts:
            return []

        self._load()

        # Tokenize with truncation to handle financial filings up to FinBERT max sequence length
        inputs = self._tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt",
        )
        inputs = {k: v.to(self._device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self._model(**inputs)
            logits = outputs.logits
            probs = F.softmax(logits, dim=-1).cpu()

        results: list[SentimentAnalysisResult] = []
        for text, prob in zip(texts, probs):
            scores_dict = {}
            for idx, label in self._index_to_label.items():
                scores_dict[label.value] = float(prob[idx])

            # Ensure all three classes exist in the scores
            sentiment_scores = SentimentScores(
                positive=scores_dict.get("positive", 0.0),
                negative=scores_dict.get("negative", 0.0),
                neutral=scores_dict.get("neutral", 0.0),
            )

            # Determine dominant label & confidence
            best_idx = int(torch.argmax(prob).item())
            dominant_label = self._index_to_label[best_idx]
            confidence = float(prob[best_idx])

            results.append(
                SentimentAnalysisResult(
                    text=text,
                    label=dominant_label,
                    confidence=confidence,
                    scores=sentiment_scores,
                )
            )

        return results


class MockFinancialSentimentAnalyzer:
    """Deterministic keyword-based sentiment analyzer for fast unit testing & offline environments."""

    def analyze(self, text: str) -> SentimentAnalysisResult:
        return self.analyze_batch([text])[0]

    def analyze_batch(self, texts: list[str]) -> list[SentimentAnalysisResult]:
        pos_keywords = {"profit", "growth", "increased", "gain", "surplus", "exceeded", "strong", "outperform"}
        neg_keywords = {"loss", "default", "risk", "declined", "decrease", "deficit", "impairment", "failure", "insolvent"}

        results = []
        for text in texts:
            lower = text.lower()
            pos_matches = sum(1 for w in pos_keywords if w in lower)
            neg_matches = sum(1 for w in neg_keywords if w in lower)

            if pos_matches > neg_matches:
                label = FinancialSentimentLabel.POSITIVE
                scores = SentimentScores(positive=0.85, negative=0.05, neutral=0.10)
                conf = 0.85
            elif neg_matches > pos_matches:
                label = FinancialSentimentLabel.NEGATIVE
                scores = SentimentScores(positive=0.05, negative=0.85, neutral=0.10)
                conf = 0.85
            else:
                label = FinancialSentimentLabel.NEUTRAL
                scores = SentimentScores(positive=0.15, negative=0.15, neutral=0.70)
                conf = 0.70

            results.append(
                SentimentAnalysisResult(
                    text=text,
                    label=label,
                    confidence=conf,
                    scores=scores,
                )
            )
        return results
