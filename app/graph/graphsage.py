"""Inductive GraphSAGE Neural Anomaly Detection."""

from app.risk.transaction.graphsage import (
    GraphSAGEAnomalyScorer,
    GraphSAGEInterface,
    GraphSAGELayer,
    GraphSAGEModel,
)

GraphSAGEAnomalyDetector = GraphSAGEAnomalyScorer

__all__ = [
    "GraphSAGEAnomalyScorer",
    "GraphSAGEAnomalyDetector",
    "GraphSAGEInterface",
    "GraphSAGELayer",
    "GraphSAGEModel",
]
