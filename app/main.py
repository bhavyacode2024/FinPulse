from fastapi import FastAPI

from app.api.credit_risk import router as credit_risk_router
from app.api.documents import router as documents_router
from app.api.guardrails import router as guardrails_router
from app.api.health import router as health_router
from app.api.market_risk import router as market_risk_router
from app.api.merger import router as merger_router
from app.api.nlp import router as nlp_router
from app.api.orchestrator import router as orchestrator_router
from app.api.retrieval import router as retrieval_router
from app.api.systemic_risk import router as systemic_risk_router
from app.api.transaction_network import router as transaction_network_router
from app.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=f"{settings.app_name} API",
        description=(
            "Decision-support platform for financial document intelligence "
            "and systemic risk assessment. Not an autonomous decision-maker."
        ),
        version=settings.app_version,
        debug=settings.debug,
    )
    app.include_router(health_router)
    app.include_router(documents_router)
    app.include_router(retrieval_router)
    app.include_router(nlp_router)
    app.include_router(market_risk_router)
    app.include_router(credit_risk_router)
    app.include_router(systemic_risk_router)
    app.include_router(transaction_network_router)
    app.include_router(guardrails_router)
    app.include_router(orchestrator_router)
    app.include_router(merger_router)
    return app






app = create_app()
