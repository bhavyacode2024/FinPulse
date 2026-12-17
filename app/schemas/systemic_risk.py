"""Pydantic schemas for the FinPulse Systemic Risk Engine (DebtRank interbank contagion).

Strict schemas enforcing mathematical traceability and data provenance.
Prototype networks must never be misrepresented as real-world banking data.
"""

from pydantic import Field, field_validator, model_validator

from app.schemas.base import DataProvenance, FinPulseModel, ValidationResult


class InstitutionNode(FinPulseModel):
    """A financial institution represented as a node in the financial network."""

    id: str = Field(..., min_length=1, description="Unique institution identifier (e.g. 'bank_alpha')")
    name: str = Field(..., min_length=1, description="Institution display name")
    capital_buffer: float = Field(
        ...,
        gt=0.0,
        description="Tier-1 capital or equity buffer (in millions USD) absorbing counterparty losses",
    )
    total_assets: float | None = Field(
        default=None,
        gt=0.0,
        description="Total assets of the institution (optional benchmark metric)",
    )
    tier: str | None = Field(
        default=None,
        description="Regulatory categorization (e.g. 'G-SIB', 'D-SIB', 'Regional')",
    )


class InterbankExposure(FinPulseModel):
    """Directed bilateral exposure between two financial institutions.

    creditor_id lends money to debtor_id. If debtor_id defaults or experiences distress,
    creditor_id suffers asset losses proportional to exposure_amount.
    """

    creditor_id: str = Field(..., min_length=1, description="Lender institution ID (asset holder)")
    debtor_id: str = Field(..., min_length=1, description="Borrower institution ID (liability holder)")
    exposure_amount: float = Field(
        ...,
        ge=0.0,
        description="Outstanding nominal interbank lending/derivative claim (in millions USD)",
    )

    @model_validator(mode="after")
    def check_no_self_exposure(self) -> "InterbankExposure":
        if self.creditor_id == self.debtor_id:
            raise ValueError(f"Self-exposure is invalid: creditor '{self.creditor_id}' cannot equal debtor.")
        return self


class NetworkGraphData(FinPulseModel):
    """Interbank network graph topology containing institutions and bilateral exposures."""

    nodes: list[InstitutionNode] = Field(..., min_length=2, description="List of financial institutions (min 2)")
    edges: list[InterbankExposure] = Field(..., description="List of bilateral interbank exposures")

    @model_validator(mode="after")
    def validate_graph_consistency(self) -> "NetworkGraphData":
        node_ids = {node.id for node in self.nodes}
        if len(node_ids) != len(self.nodes):
            raise ValueError("Duplicate node IDs found in network definition.")

        for edge in self.edges:
            if edge.creditor_id not in node_ids:
                raise ValueError(
                    f"Edge creditor_id '{edge.creditor_id}' does not exist in node definitions."
                )
            if edge.debtor_id not in node_ids:
                raise ValueError(
                    f"Edge debtor_id '{edge.debtor_id}' does not exist in node definitions."
                )
        return self


class InitialShock(FinPulseModel):
    """Initial distress shock applied to an institution to trigger contagion."""

    shocked_node_id: str = Field(..., min_length=1, description="Node ID of initially shocked institution")
    shock_magnitude: float = Field(
        ...,
        gt=0.0,
        le=1.0,
        description="Initial equity distress fraction h_0 in (0.0, 1.0] (1.0 = total default)",
    )
    description: str | None = Field(
        default=None,
        description="Description of the macro/idiosyncratic trigger (e.g. 'Liquidity shock / failure')",
    )


class PropagationRound(FinPulseModel):
    """Detailed trace of contagion propagation at a specific simulation round t."""

    round_number: int = Field(..., ge=0, description="Round index (0 = initial shock)")
    newly_affected_nodes: list[str] = Field(
        default_factory=list,
        description="Node IDs whose distress increased in this round",
    )
    newly_defaulted_nodes: list[str] = Field(
        default_factory=list,
        description="Node IDs that newly crossed distress threshold h_i >= 1.0 in this round",
    )
    node_distress: dict[str, float] = Field(
        ...,
        description="Current equity distress level h_i(t) in [0.0, 1.0] for all nodes",
    )
    node_losses: dict[str, float] = Field(
        ...,
        description="Current nominal capital loss (h_i * E_i) for all nodes (in millions USD)",
    )
    round_capital_loss: float = Field(
        ...,
        ge=0.0,
        description="Incremental capital loss incurred across all institutions during this round",
    )
    cumulative_network_loss: float = Field(
        ...,
        ge=0.0,
        description="Cumulative capital loss across all institutions up to this round",
    )


class SystemicMetrics(FinPulseModel):
    """High-level systemic risk impact summary metrics."""

    initial_shocked_node: str
    initial_shock_magnitude: float
    total_rounds: int
    defaulted_nodes: list[str] = Field(
        ...,
        description="All nodes that became insolvent (h_i >= 1.0) by the end of simulation",
    )
    blast_radius: int = Field(
        ...,
        ge=0,
        description="Count of secondary bank defaults caused by the contagion (excluding initial shock if already counted)",
    )
    total_default_count: int = Field(
        ...,
        ge=0,
        description="Total number of defaulted nodes (including initial shocked node if defaulted)",
    )
    total_capital_at_risk: float = Field(
        ...,
        gt=0.0,
        description="Sum of all institutions' capital buffers (sum E_i)",
    )
    total_network_loss: float = Field(
        ...,
        ge=0.0,
        description="Sum of all nominal capital losses (sum h_i * E_i)",
    )
    loss_percentage: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Percentage of total system capital wiped out by the cascade",
    )
    systemic_vulnerability_index: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="DebtRank SVI: equity-weighted net distress induced across counterparties sum(v_i * (h_i(T) - h_i(0)))",
    )
    total_debtrank: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Aggregate DebtRank score: equity-weighted final distress sum(v_i * h_i(T))",
    )


class SystemicRiskRequest(FinPulseModel):
    """Input payload for systemic risk DebtRank simulation."""

    network: NetworkGraphData
    shock: InitialShock
    max_rounds: int = Field(default=50, ge=1, le=500, description="Safety limit on cascade iterations")
    convergence_threshold: float = Field(
        default=1e-6,
        gt=0.0,
        le=1e-2,
        description="Distress increment threshold below which propagation halts",
    )
    provenance: DataProvenance = Field(
        default=DataProvenance.PROTOTYPE,
        description="Provenance flag. Must be 'synthetic' or 'prototype' for test datasets",
    )

    @field_validator("shock")
    @classmethod
    def validate_shock_node_in_network(cls, shock: InitialShock, info) -> InitialShock:
        # Note: network validation will happen in service or validator if available
        return shock

    @model_validator(mode="after")
    def check_shock_target_in_network(self) -> "SystemicRiskRequest":
        node_ids = {n.id for n in self.network.nodes}
        if self.shock.shocked_node_id not in node_ids:
            raise ValueError(
                f"Shocked node '{self.shock.shocked_node_id}' is not in the network's node set."
            )
        return self


class SystemicRiskResponse(FinPulseModel):
    """Comprehensive DebtRank cascade result for decision-support and viva presentation."""

    metrics: SystemicMetrics
    final_distress: dict[str, float] = Field(..., description="Final distress level h_i for each institution [0, 1]")
    final_losses: dict[str, float] = Field(..., description="Final nominal dollar loss for each institution")
    impact_matrix: dict[str, dict[str, float]] = Field(
        ...,
        description="Normalized impact coefficient matrix Lambda_ij = A_ij / E_i (creditor i, debtor j)",
    )
    rounds: list[PropagationRound] = Field(..., description="Full round-by-round contagion trajectory")
    validation: ValidationResult
    provenance: DataProvenance
    disclaimer: str = (
        "FinPulse Systemic Risk Engine: Prototype simulation based on Battiston et al. (2012) DebtRank. "
        "Intended for decision support, macroprudential scenario analysis, and academic demonstration; "
        "synthetic networks do not reflect real-world banking institutions."
    )
