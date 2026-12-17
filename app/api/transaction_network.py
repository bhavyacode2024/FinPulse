"""FastAPI endpoints for Transaction Network Analysis and AML Graph Intelligence."""

from fastapi import APIRouter, HTTPException

from app.schemas.transaction_network import (
    TransactionAnalysisRequest,
    TransactionAnalysisResponse,
    TransactionGraphData,
)
from app.services import transaction_service

router = APIRouter(prefix="/risk/transaction", tags=["transaction_network"])


@router.post("/analyze", response_model=TransactionAnalysisResponse)
def analyze_transaction_network(
    request: TransactionAnalysisRequest,
) -> TransactionAnalysisResponse:
    """Analyze transaction network topology for circular flows, structuring, and GraphSAGE anomaly signals.

    Flags explainable subgraphs with decision-support compliance classifications
    ('suspicious pattern detected' / 'requires investigation').
    """
    try:
        return transaction_service.run_transaction_network_analysis(request)
    except ValueError as e:
        raise HTTPException(status_code=422, detail={"message": str(e)})
    except Exception as e:
        raise HTTPException(
            status_code=500, detail={"message": f"Transaction analysis failure: {str(e)}"}
        )


@router.get("/synthetic-dataset", response_model=TransactionGraphData)
def get_synthetic_dataset() -> TransactionGraphData:
    """Retrieve clearly labelled synthetic transaction network dataset.

    DISCLAIMER: Benchmark prototype data only; does not represent real financial transactions.
    """
    return transaction_service.get_synthetic_dataset()
