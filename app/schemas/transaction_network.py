"""Pydantic schemas for the FinPulse Transaction Network Analysis Module.

Strict schemas enforcing AML explainability, graph connectivity, and cautious wording.
All flagged subgraphs are labelled as 'suspicious pattern detected' or 'requires investigation',
never 'confirmed fraud'.
"""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import Field, field_validator, model_validator

from app.schemas.base import DataProvenance, FinPulseModel, ValidationResult


class InvestigationStatus(str, Enum):
    """Compliance wording: never label patterns as confirmed fraud."""

    SUSPICIOUS_PATTERN_DETECTED = "suspicious pattern detected"
    REQUIRES_INVESTIGATION = "requires investigation"
    NORMAL = "normal activity"


class PatternType(str, Enum):
    """Categorization of detected graph topologies."""

    CIRCULAR_FLOW = "circular_transaction_loop"
    STRUCTURING_FAN_OUT = "structuring_fan_out"
    STRUCTURING_FAN_IN = "structuring_fan_in"
    SHARED_IDENTIFIER_RING = "shared_identifier_ring"
    RAPID_PASS_THROUGH = "rapid_pass_through"
    BENIGN = "benign_activity"


class AccountNode(FinPulseModel):
    """User or account entity represented as a graph node."""

    account_id: str = Field(..., min_length=1, description="Unique account/user identifier")
    account_type: str = Field(default="individual", description="Account type (e.g. 'individual', 'corporate')")
    risk_tier: str = Field(default="standard", description="KYC/AML risk rating (e.g. 'low', 'standard', 'high')")
    device_id: str | None = Field(default=None, description="Primary device identifier used for login/transfers")
    ip_address: str | None = Field(default=None, description="Primary IP address associated with account")
    phone_number: str | None = Field(default=None, description="Registered contact phone number")
    declared_monthly_volume: float | None = Field(
        default=None, ge=0.0, description="Expected monthly turnover in USD"
    )


class TransactionEdge(FinPulseModel):
    """Directed financial transaction edge between source and target account."""

    transaction_id: str = Field(..., min_length=1, description="Unique transaction reference ID")
    source_account_id: str = Field(..., min_length=1, description="Originator/sender account ID")
    target_account_id: str = Field(..., min_length=1, description="Beneficiary/receiver account ID")
    amount: float = Field(..., gt=0.0, description="Transaction amount in USD")
    timestamp: datetime = Field(..., description="Timestamp of transaction execution")
    channel: str = Field(default="wire", description="Transfer channel (e.g. 'wire', 'ach', 'crypto', 'internal')")
    device_id: str | None = Field(default=None, description="Device ID used at transaction initiation")
    ip_address: str | None = Field(default=None, description="IP address used at transaction initiation")

    @model_validator(mode="after")
    def check_no_self_transaction(self) -> "TransactionEdge":
        if self.source_account_id == self.target_account_id:
            raise ValueError(f"Self-transaction forbidden: {self.source_account_id}")
        return self


class SharedIdentifierLink(FinPulseModel):
    """Undirected association edge linking accounts that share hardware or contact identifiers."""

    account_id_1: str = Field(..., min_length=1)
    account_id_2: str = Field(..., min_length=1)
    identifier_type: str = Field(..., description="'device_id', 'ip_address', or 'phone_number'")
    identifier_value: str = Field(..., min_length=1)

    @model_validator(mode="after")
    def check_distinct_accounts(self) -> "SharedIdentifierLink":
        if self.account_id_1 == self.account_id_2:
            raise ValueError("Shared identifier accounts must be distinct")
        return self


class TransactionGraphData(FinPulseModel):
    """Complete transaction network graph payload."""

    nodes: list[AccountNode] = Field(..., min_length=2, description="Accounts in network")
    transactions: list[TransactionEdge] = Field(..., description="Bilateral transaction edges")
    shared_identifiers: list[SharedIdentifierLink] = Field(
        default_factory=list, description="Shared identifier links (optional)"
    )

    @model_validator(mode="after")
    def validate_graph_entities(self) -> "TransactionGraphData":
        node_ids = {node.account_id for node in self.nodes}
        if len(node_ids) != len(self.nodes):
            raise ValueError("Duplicate account_id values found in nodes list.")

        for tx in self.transactions:
            if tx.source_account_id not in node_ids:
                raise ValueError(f"Transaction source '{tx.source_account_id}' not found in nodes.")
            if tx.target_account_id not in node_ids:
                raise ValueError(f"Transaction target '{tx.target_account_id}' not found in nodes.")

        for link in self.shared_identifiers:
            if link.account_id_1 not in node_ids:
                raise ValueError(f"Shared link account_1 '{link.account_id_1}' not found in nodes.")
            if link.account_id_2 not in node_ids:
                raise ValueError(f"Shared link account_2 '{link.account_id_2}' not found in nodes.")

        return self


class CircularPath(FinPulseModel):
    """Detected closed transaction cycle indicative of round-tripping or layering."""

    cycle_accounts: list[str] = Field(..., min_length=3, description="Ordered cycle of accounts e.g. [A, B, C, A]")
    cycle_length: int = Field(..., ge=3, description="Number of hops in the closed loop")
    total_volume: float = Field(..., ge=0.0, description="Sum of transaction amounts participating in the cycle")
    min_amount: float = Field(..., ge=0.0, description="Bottleneck amount in the cycle")
    transaction_ids: list[str] = Field(default_factory=list, description="Transaction IDs making up the cycle")
    description: str = "Directed cycle detected: potential layering/round-tripping requires investigation."


class SuspiciousConnectivity(FinPulseModel):
    """Metrics and clusters identified via topological connectivity analysis."""

    high_fan_out_accounts: list[str] = Field(
        default_factory=list,
        description="Accounts dispersing funds to unusually high count of counterparties (structuring / smurfing)",
    )
    high_fan_in_accounts: list[str] = Field(
        default_factory=list,
        description="Accounts aggregating funds from unusually high count of counterparties (funnel accounts)",
    )
    shared_identifier_clusters: list[list[str]] = Field(
        default_factory=list,
        description="Cliques or connected components sharing device/IP/phone identifiers",
    )
    rapid_pass_through_accounts: list[str] = Field(
        default_factory=list,
        description="Accounts with near-zero retention holding funds for minimal duration",
    )


class FlaggedSubgraph(FinPulseModel):
    """An isolated, explainable subgraph flagged for human investigator review."""

    subgraph_id: str = Field(..., description="Unique subgraph reference")
    pattern_type: PatternType
    status: InvestigationStatus = InvestigationStatus.REQUIRES_INVESTIGATION
    anomaly_score: float = Field(..., ge=0.0, le=1.0, description="Graph anomaly score in [0.0, 1.0]")
    involved_accounts: list[str] = Field(..., description="Accounts participating in this subgraph")
    involved_transactions: list[str] = Field(default_factory=list, description="Transactions in this subgraph")
    explanation: str = Field(..., description="Auditable compliance explanation for why this pattern was flagged")
    investigator_action: str = Field(
        default="Review counterparty relationships, verify source of funds, and conduct enhanced due diligence (EDD).",
        description="Actionable recommended next step for AML analyst",
    )


class TransactionAnalysisRequest(FinPulseModel):
    """Request payload for transaction network analysis."""

    network: TransactionGraphData
    max_cycle_length: int = Field(default=5, ge=3, le=10, description="Maximum cycle length to search for")
    anomaly_threshold: float = Field(
        default=0.65, ge=0.0, le=1.0, description="Threshold above which subgraphs are flagged"
    )
    use_graphsage: bool = Field(default=True, description="Whether to compute inductive GraphSAGE embeddings")
    provenance: DataProvenance = Field(
        default=DataProvenance.SYNTHETIC,
        description="Provenance of transaction data (must be 'synthetic' for test datasets)",
    )


class TransactionAnalysisResponse(FinPulseModel):
    """Comprehensive transaction network analysis response."""

    total_accounts: int
    total_transactions: int
    circular_patterns: list[CircularPath]
    connectivity_analysis: SuspiciousConnectivity
    flagged_subgraphs: list[FlaggedSubgraph]
    account_anomaly_scores: dict[str, float] = Field(
        ..., description="GraphSAGE / structural anomaly score per account [0.0, 1.0]"
    )
    validation: ValidationResult
    provenance: DataProvenance
    disclaimer: str = (
        "FinPulse Transaction Network Intelligence: Algorithmic decision-support module. "
        "Flagged patterns denote 'suspicious pattern detected' or 'requires investigation' "
        "and do NOT constitute confirmed fraud or regulatory violation."
    )
