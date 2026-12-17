"""IFRS 3 / ASC 805 Pro-Forma Purchase Accounting & Synergy Simulation Engine (Phase 6).

Explicitly models acquisition premiums, purchase consideration mix (cash, debt, stock),
goodwill creation, target equity elimination, integration costs, and run-rate synergies
as separate, transparent assumptions rather than naively summing two balance sheets.
"""

from __future__ import annotations

from pydantic import Field

from app.guardrails import validate_accounting_identity
from app.schemas.base import FinPulseModel, ValidationResult


class MergerPurchaseAssumptions(FinPulseModel):
    """Explicit, user-editable assumptions for hypothetical merger / acquisition modeling."""

    acquisition_premium_pct: float = Field(
        default=20.0,
        ge=0.0,
        le=200.0,
        description="Acquisition premium (%) over Company B's standalone equity value",
    )
    cash_funding_pct: float = Field(
        default=30.0,
        ge=0.0,
        le=100.0,
        description="Share of purchase price paid from existing balance-sheet cash (%)",
    )
    debt_funding_pct: float = Field(
        default=40.0,
        ge=0.0,
        le=100.0,
        description="Share of purchase price funded via new acquisition debt (%)",
    )
    stock_funding_pct: float = Field(
        default=30.0,
        ge=0.0,
        le=100.0,
        description="Share of purchase price funded by issuing new Company A shares (%)",
    )
    identifiable_asset_step_up_pct: float = Field(
        default=5.0,
        ge=0.0,
        le=50.0,
        description="Fair-value step-up (%) on Company B's identifiable net assets",
    )
    integration_cost_m: float = Field(
        default=15.0,
        ge=0.0,
        description="One-time post-merger integration & restructuring cost ($M)",
    )
    annual_cost_synergy_m: float = Field(
        default=20.0,
        ge=0.0,
        description="Modeled run-rate annual operating cost synergies ($M, separate assumption)",
    )
    annual_revenue_synergy_m: float = Field(
        default=10.0,
        ge=0.0,
        description="Modeled run-rate annual cross-sell revenue synergies ($M, separate assumption)",
    )


class ProFormaMergerResult(FinPulseModel):
    """Output of the hypothetical combined-company purchase accounting calculation."""

    # Standalone inputs ($M)
    company_a_assets_m: float
    company_a_liabilities_m: float
    company_a_equity_m: float
    company_b_assets_m: float
    company_b_liabilities_m: float
    company_b_equity_m: float

    # Naive sum (for comparison only)
    naive_combined_assets_m: float
    naive_combined_liabilities_m: float
    naive_combined_equity_m: float

    # Purchase accounting adjustments ($M)
    purchase_consideration_m: float
    cash_used_m: float
    new_acquisition_debt_m: float
    new_equity_issued_m: float
    identifiable_asset_step_up_m: float
    goodwill_created_m: float
    target_equity_eliminated_m: float
    integration_cost_m: float

    # Pro-Forma Combined Balance Sheet ($M, excluding synergies)
    pro_forma_assets_m: float
    pro_forma_liabilities_m: float
    pro_forma_equity_m: float
    pro_forma_debt_to_equity: float

    # Separately tracked synergy scenario ($M)
    standalone_combined_revenue_m: float
    standalone_combined_ebit_m: float
    synergy_adjusted_revenue_m: float
    synergy_adjusted_ebit_m: float
    net_year1_synergy_impact_m: float

    assumptions: MergerPurchaseAssumptions
    data_classification: str = "SIMULATED_PRO_FORMA_SCENARIO"
    accounting_validation: ValidationResult
    limitations: list[str] = Field(default_factory=list)


def compute_pro_forma_merger(
    a_assets_m: float,
    a_liab_m: float,
    a_equity_m: float,
    b_assets_m: float,
    b_liab_m: float,
    b_equity_m: float,
    a_revenue_m: float = 0.0,
    b_revenue_m: float = 0.0,
    a_ebit_m: float = 0.0,
    b_ebit_m: float = 0.0,
    assumptions: MergerPurchaseAssumptions | None = None,
    limitations: list[str] | None = None,
) -> ProFormaMergerResult:
    """Compute IFRS 3 / ASC 805 purchase-accounting pro-forma balance sheet and synergy scenario."""
    assump = assumptions or MergerPurchaseAssumptions()
    lims = list(limitations or [])

    # Normalize funding weights if they don't sum to 100%
    total_w = assump.cash_funding_pct + assump.debt_funding_pct + assump.stock_funding_pct
    if total_w <= 0:
        w_cash, w_debt, w_stock = 0.0, 0.5, 0.5
    else:
        w_cash = assump.cash_funding_pct / total_w
        w_debt = assump.debt_funding_pct / total_w
        w_stock = assump.stock_funding_pct / total_w

    naive_assets = a_assets_m + b_assets_m
    naive_liab = a_liab_m + b_liab_m
    naive_equity = a_equity_m + b_equity_m

    # Purchase price based on Company B book equity + acquisition premium
    base_b_equity = max(b_equity_m, 1.0)
    purchase_price = base_b_equity * (1.0 + assump.acquisition_premium_pct / 100.0)

    cash_used = purchase_price * w_cash
    new_debt = purchase_price * w_debt
    new_equity_issued = purchase_price * w_stock

    # Fair value step-up on target identifiable net assets
    step_up = max(0.0, b_equity_m) * (assump.identifiable_asset_step_up_pct / 100.0)
    identifiable_net_assets = b_equity_m + step_up

    # Goodwill = Purchase Price - Identifiable Net Assets (if positive; else bargain purchase gain)
    excess = purchase_price - identifiable_net_assets
    goodwill = max(0.0, excess)
    bargain_gain = max(0.0, -excess)

    # Pro-Forma Assets = A_Assets + B_Assets - Cash_Used + Step_Up + Goodwill - Integration_Cost_Cash
    pf_assets = (
        a_assets_m
        + b_assets_m
        - cash_used
        + step_up
        + goodwill
        - assump.integration_cost_m
    )
    # Pro-Forma Liabilities = A_Liab + B_Liab + New_Acquisition_Debt
    pf_liab = a_liab_m + b_liab_m + new_debt
    # Pro-Forma Equity = A_Equity + New_Equity_Issued + Bargain_Gain - Integration_Cost (B_Equity is eliminated!)
    pf_equity = a_equity_m + new_equity_issued + bargain_gain - assump.integration_cost_m

    pf_dte = round(pf_liab / max(pf_equity, 1.0), 4)

    # Verify pro-forma accounting identity (Assets == Liabilities + Equity)
    acc_val = validate_accounting_identity(
        assets=pf_assets,
        liabilities=pf_liab,
        equity=pf_equity,
    )

    standalone_rev = a_revenue_m + b_revenue_m
    standalone_ebit = a_ebit_m + b_ebit_m
    syn_rev = standalone_rev + assump.annual_revenue_synergy_m
    syn_ebit = standalone_ebit + assump.annual_cost_synergy_m + (0.25 * assump.annual_revenue_synergy_m)
    net_y1_synergy = (
        assump.annual_cost_synergy_m
        + (0.25 * assump.annual_revenue_synergy_m)
        - assump.integration_cost_m
    )

    return ProFormaMergerResult(
        company_a_assets_m=round(a_assets_m, 2),
        company_a_liabilities_m=round(a_liab_m, 2),
        company_a_equity_m=round(a_equity_m, 2),
        company_b_assets_m=round(b_assets_m, 2),
        company_b_liabilities_m=round(b_liab_m, 2),
        company_b_equity_m=round(b_equity_m, 2),
        naive_combined_assets_m=round(naive_assets, 2),
        naive_combined_liabilities_m=round(naive_liab, 2),
        naive_combined_equity_m=round(naive_equity, 2),
        purchase_consideration_m=round(purchase_price, 2),
        cash_used_m=round(cash_used, 2),
        new_acquisition_debt_m=round(new_debt, 2),
        new_equity_issued_m=round(new_equity_issued, 2),
        identifiable_asset_step_up_m=round(step_up, 2),
        goodwill_created_m=round(goodwill, 2),
        target_equity_eliminated_m=round(b_equity_m, 2),
        integration_cost_m=round(assump.integration_cost_m, 2),
        pro_forma_assets_m=round(pf_assets, 2),
        pro_forma_liabilities_m=round(pf_liab, 2),
        pro_forma_equity_m=round(pf_equity, 2),
        pro_forma_debt_to_equity=pf_dte,
        standalone_combined_revenue_m=round(standalone_rev, 2),
        standalone_combined_ebit_m=round(standalone_ebit, 2),
        synergy_adjusted_revenue_m=round(syn_rev, 2),
        synergy_adjusted_ebit_m=round(syn_ebit, 2),
        net_year1_synergy_impact_m=round(net_y1_synergy, 2),
        assumptions=assump,
        accounting_validation=acc_val,
        limitations=lims,
    )
