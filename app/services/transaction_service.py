"""Service layer for Transaction Network Intelligence and AML Analysis."""

from app.risk.transaction import (
    analyze_transaction_network,
    generate_synthetic_transaction_dataset,
)
from app.schemas.transaction_network import (
    TransactionAnalysisRequest,
    TransactionAnalysisResponse,
    TransactionGraphData,
)


def get_synthetic_dataset() -> TransactionGraphData:
    """Retrieve clearly labelled synthetic transaction benchmark dataset."""
    return generate_synthetic_transaction_dataset()


def run_transaction_network_analysis(
    request: TransactionAnalysisRequest,
) -> TransactionAnalysisResponse:
    """Execute topological pattern recognition, circular cycle detection, and GraphSAGE scoring."""
    return analyze_transaction_network(request)
