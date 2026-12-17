"""Generate clearly labelled SYNTHETIC credit risk dataset for FinPulse.

NOTICE:
This dataset is synthetic test data created specifically for FinPulse model
training and integration tests. It contains simulated borrower and corporate financial
metrics and does NOT represent real financial accounts.

Outputs:
data/synthetic/credit_risk_synthetic.csv
"""

from pathlib import Path
import numpy as np
import pandas as pd

OUT_FILE = Path("data/synthetic/credit_risk_synthetic.csv")


def generate_synthetic_credit_dataset(
    n_samples: int = 5_000,
    random_seed: int = 42,
) -> pd.DataFrame:
    rng = np.random.default_rng(random_seed)

    # 1. Financial balance sheet ratios
    # Leverage (debt to equity) centered around 1.8 - 2.0 with right skew
    debt_to_equity = np.clip(rng.lognormal(mean=0.6, sigma=0.5, size=n_samples), 0.1, 15.0)

    # Liquidity (current ratio) centered around 1.3 - 1.5
    current_ratio = np.clip(rng.normal(loc=1.4, scale=0.4, size=n_samples), 0.2, 5.0)

    # Interest coverage ratio (EBIT / interest expense)
    interest_coverage = rng.normal(loc=3.5, scale=2.5, size=n_samples)

    # Operating margin (-10% to +35%)
    operating_margin = np.clip(rng.normal(loc=0.12, scale=0.10, size=n_samples), -0.5, 0.6)

    # Asset scale ($M)
    total_assets_m = np.clip(rng.exponential(scale=500.0, size=n_samples) + 10.0, 5.0, 25_000.0)

    # 2. Alternative behavioral data (telemetry / UPI velocity)
    tx_velocity_30m = rng.poisson(lam=8.0, size=n_samples).astype(float)

    # Utility bill punctuality score [0.0, 1.0]
    utility_bill_punctuality = np.clip(rng.beta(a=7.0, b=2.0, size=n_samples), 0.05, 1.0)

    # Hard inquiries last 6m
    credit_inquiries_last_6m = rng.poisson(lam=1.5, size=n_samples)

    # 3. Non-linear default risk probability simulation (latent log-odds)
    # Higher debt_to_equity, lower current_ratio, lower interest_coverage,
    # high tx_velocity, low utility punctuality, high inquiries -> higher default probability
    log_odds = (
        -3.5
        + 0.55 * (debt_to_equity - 1.8)
        - 1.20 * (current_ratio - 1.4)
        - 0.35 * (interest_coverage - 3.5)
        - 2.50 * operating_margin
        + 0.08 * (tx_velocity_30m - 8.0)
        - 3.20 * (utility_bill_punctuality - 0.75)
        + 0.45 * credit_inquiries_last_6m
    )

    probs = 1.0 / (1.0 + np.exp(-log_odds))
    # Binary target (default = 1, non-default = 0)
    defaults = (rng.uniform(size=n_samples) < probs).astype(int)

    df = pd.DataFrame(
        {
            "debt_to_equity": np.round(debt_to_equity, 3),
            "current_ratio": np.round(current_ratio, 3),
            "interest_coverage": np.round(interest_coverage, 3),
            "operating_margin": np.round(operating_margin, 4),
            "total_assets_m": np.round(total_assets_m, 2),
            "tx_velocity_30m": np.round(tx_velocity_30m, 1),
            "utility_bill_punctuality": np.round(utility_bill_punctuality, 4),
            "credit_inquiries_last_6m": credit_inquiries_last_6m,
            "default_label": defaults,
            "data_provenance": "synthetic",
        }
    )

    return df


def main():
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df = generate_synthetic_credit_dataset()
    df.to_csv(OUT_FILE, index=False)
    default_rate = df["default_label"].mean() * 100
    print(f"Generated synthetic credit dataset: {OUT_FILE}")
    print(f"Total samples: {len(df)}, Simulated default rate: {default_rate:.2f}%")


if __name__ == "__main__":
    main()
