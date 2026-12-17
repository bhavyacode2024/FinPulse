"""Feature Preprocessing Pipeline for Credit Risk.

Standardizes input features into aligned tabular formats for LightGBM training and inference.
"""

import numpy as np
import pandas as pd

from app.schemas.credit_risk import CreditFeatures

CREDIT_FEATURE_NAMES = [
    "debt_to_equity",
    "current_ratio",
    "interest_coverage",
    "operating_margin",
    "total_assets_m",
    "tx_velocity_30m",
    "utility_bill_punctuality",
    "credit_inquiries_last_6m",
]


class CreditFeaturePreprocessor:
    """Encapsulates feature extraction, alignment, and numerical sanity checks."""

    def __init__(self):
        self.feature_names = list(CREDIT_FEATURE_NAMES)

    def to_dataframe(self, features: CreditFeatures) -> pd.DataFrame:
        """Convert a single CreditFeatures Pydantic model into a 1-row DataFrame."""
        data = {
            "debt_to_equity": [float(features.debt_to_equity)],
            "current_ratio": [float(features.current_ratio)],
            "interest_coverage": [float(features.interest_coverage)],
            "operating_margin": [float(features.operating_margin)],
            "total_assets_m": [float(features.total_assets_m)],
            "tx_velocity_30m": [float(features.tx_velocity_30m)],
            "utility_bill_punctuality": [float(features.utility_bill_punctuality)],
            "credit_inquiries_last_6m": [float(features.credit_inquiries_last_6m)],
        }
        df = pd.DataFrame(data)[self.feature_names]
        return df

    def to_batch_dataframe(self, features_list: list[CreditFeatures]) -> pd.DataFrame:
        """Convert a list of CreditFeatures into an aligned multi-row DataFrame."""
        rows = [
            {
                "debt_to_equity": float(f.debt_to_equity),
                "current_ratio": float(f.current_ratio),
                "interest_coverage": float(f.interest_coverage),
                "operating_margin": float(f.operating_margin),
                "total_assets_m": float(f.total_assets_m),
                "tx_velocity_30m": float(f.tx_velocity_30m),
                "utility_bill_punctuality": float(f.utility_bill_punctuality),
                "credit_inquiries_last_6m": float(f.credit_inquiries_last_6m),
            }
            for f in features_list
        ]
        df = pd.DataFrame(rows)[self.feature_names]
        return df

    def clean_matrix(self, df: pd.DataFrame) -> np.ndarray:
        """Validate and return float64 2D numpy array, replacing NaNs with column medians."""
        clean_df = df[self.feature_names].copy()
        clean_df = clean_df.fillna(clean_df.median())
        return clean_df.to_numpy(dtype=np.float64)
