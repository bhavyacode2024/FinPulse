"""GraphSAGE-compatible neural architecture and inductive neighborhood aggregation for transaction risk.

Mathematical formulation based on Hamilton et al. (2017):
'Inductive Representation Learning on Large Graphs' (NeurIPS).

Key Architecture:
-----------------
1. Node Feature Extraction:
   x_v in R^d encodes financial flow characteristics (volumes, degrees, velocity).
2. Neighborhood Aggregation:
   h_{N(v)}^{(k)} = MEAN({ h_u^{(k-1)}, forall u in N(v) })
3. Concatenation and Transformation:
   h_v^{(k)} = ReLU( W^{(k)} * [ h_v^{(k-1)} || h_{N(v)}^{(k)} ] )
   h_v^{(k)} = h_v^{(k)} / ||h_v^{(k)}||_2  (L2 normalization)
4. Anomaly Scoring Head:
   score_v = Sigmoid( W_score * h_v^{(K)} + b )
"""

from typing import Protocol, runtime_checkable
import torch
import torch.nn as nn
import torch.nn.functional as F

from app.risk.transaction.graph_builder import extract_node_feature_matrix
from app.schemas.transaction_network import TransactionGraphData


class GraphSAGELayer(nn.Module):
    """Single GraphSAGE layer with mean aggregation and self-neighborhood concatenation."""

    def __init__(self, in_features: int, out_features: int):
        super().__init__()
        # Input to linear projection is in_features * 2 because of [self || neighbor_agg]
        self.linear = nn.Linear(in_features * 2, out_features)

    def forward(
        self,
        x: torch.Tensor,
        adj_indices: list[list[int]],
    ) -> torch.Tensor:
        """Parameters:

        x : torch.Tensor of shape (N, in_features)
        adj_indices : list of neighbor index lists for each node in [0, N-1]
        """
        num_nodes = x.size(0)
        device = x.device

        # Compute mean neighbor aggregation
        neighbor_reps = []
        for i in range(num_nodes):
            nbrs = adj_indices[i]
            if len(nbrs) > 0:
                nbr_tensor = x[nbrs]
                mean_agg = nbr_tensor.mean(dim=0)
            else:
                # If isolated, fall back to self-features
                mean_agg = x[i]
            neighbor_reps.append(mean_agg)

        agg_tensor = torch.stack(neighbor_reps, dim=0)

        # Concatenate self-representation with aggregated neighborhood representation
        combined = torch.cat([x, agg_tensor], dim=1)  # (N, in_features * 2)

        # Linear transform + ReLU
        out = F.relu(self.linear(combined))

        # L2 normalize node embeddings
        out = F.normalize(out, p=2, dim=1)
        return out


class GraphSAGEModel(nn.Module):
    """2-layer GraphSAGE encoder with anomaly scoring head."""

    def __init__(self, in_features: int = 8, hidden_dim: int = 16, embedding_dim: int = 8):
        super().__init__()
        self.layer1 = GraphSAGELayer(in_features, hidden_dim)
        self.layer2 = GraphSAGELayer(hidden_dim, embedding_dim)
        self.scorer = nn.Sequential(
            nn.Linear(embedding_dim, 4),
            nn.ReLU(),
            nn.Linear(4, 1),
            nn.Sigmoid(),
        )

        # Initialize weights with standard deterministic seed for stability
        torch.manual_seed(42)
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.xavier_uniform_(m.weight)
                if m.bias is not None:
                    nn.init.zeros_(m.bias)

    def encode(self, x: torch.Tensor, adj_indices: list[list[int]]) -> torch.Tensor:
        """Compute inductive node representations."""
        h1 = self.layer1(x, adj_indices)
        h2 = self.layer2(h1, adj_indices)
        return h2

    def forward(self, x: torch.Tensor, adj_indices: list[list[int]]) -> torch.Tensor:
        """Compute anomaly probabilities for all nodes in graph."""
        embeddings = self.encode(x, adj_indices)
        scores = self.scorer(embeddings).squeeze(-1)  # (N,)
        return scores


@runtime_checkable
class GraphSAGEInterface(Protocol):
    """Abstract interface defining the contract for GraphSAGE transaction intelligence."""

    def extract_features(
        self, network: TransactionGraphData
    ) -> tuple[torch.Tensor, list[str], dict[str, list[str]]]:
        """Extract node features and neighborhood dictionary."""
        ...

    def compute_node_embeddings(self, network: TransactionGraphData) -> dict[str, list[float]]:
        """Return dense vector representations for all accounts."""
        ...

    def compute_anomaly_scores(self, network: TransactionGraphData) -> dict[str, float]:
        """Compute anomaly scores in [0.0, 1.0] for all accounts."""
        ...


class GraphSAGEAnomalyScorer:
    """Production implementation of GraphSAGEInterface."""

    def __init__(self, in_features: int = 8, hidden_dim: int = 16, embedding_dim: int = 8):
        self.model = GraphSAGEModel(
            in_features=in_features, hidden_dim=hidden_dim, embedding_dim=embedding_dim
        )
        self.model.eval()

    def extract_features(
        self, network: TransactionGraphData
    ) -> tuple[torch.Tensor, list[str], dict[str, list[str]]]:
        return extract_node_feature_matrix(network)

    def _prepare_adj_indices(
        self, account_ids: list[str], adj_dict: dict[str, list[str]]
    ) -> list[list[int]]:
        acc_to_idx = {acc: i for i, acc in enumerate(account_ids)}
        adj_indices: list[list[int]] = []
        for acc in account_ids:
            nbr_indices = [acc_to_idx[nbr] for nbr in adj_dict.get(acc, []) if nbr in acc_to_idx]
            adj_indices.append(nbr_indices)
        return adj_indices

    def compute_node_embeddings(self, network: TransactionGraphData) -> dict[str, list[float]]:
        features_tensor, account_ids, adj_dict = self.extract_features(network)
        adj_indices = self._prepare_adj_indices(account_ids, adj_dict)

        with torch.no_grad():
            embeddings = self.model.encode(features_tensor, adj_indices)

        return {
            acc: [round(float(val), 5) for val in embeddings[i]]
            for i, acc in enumerate(account_ids)
        }

    def compute_anomaly_scores(self, network: TransactionGraphData) -> dict[str, float]:
        features_tensor, account_ids, adj_dict = self.extract_features(network)
        adj_indices = self._prepare_adj_indices(account_ids, adj_dict)

        with torch.no_grad():
            scores = self.model(features_tensor, adj_indices)

        return {acc: round(float(scores[i]), 4) for i, acc in enumerate(account_ids)}


# Singleton instance for inference
_default_scorer: GraphSAGEAnomalyScorer | None = None


def get_graphsage_scorer() -> GraphSAGEAnomalyScorer:
    global _default_scorer
    if _default_scorer is None:
        _default_scorer = GraphSAGEAnomalyScorer()
    return _default_scorer
