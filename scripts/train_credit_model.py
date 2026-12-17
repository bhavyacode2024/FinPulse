"""Train and Evaluate the FinPulse LightGBM Credit Risk Model.

Loads the synthetic credit dataset, trains LightGBM, calculates TreeSHAP attributions,
evaluates out-of-sample metrics, and persists the trained artifact to disk.

Usage:
    python -m scripts.train_credit_model
"""

from pathlib import Path
import sys

# Ensure repository root is on sys.path for direct execution
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import pandas as pd
from sklearn.model_selection import train_test_split

from app.risk.credit.model import LightGBMCreditModel
from app.risk.credit.pipeline import CREDIT_FEATURE_NAMES
from app.schemas.credit_risk import CreditFeatures

DATA_PATH = Path("data/synthetic/credit_risk_synthetic.csv")
MODEL_DIR = Path("data/models")
MODEL_PATH = MODEL_DIR / "credit_lgbm.joblib"


def main():
    if not DATA_PATH.exists():
        from scripts.generate_synthetic_credit_data import main as gen_data
        print("Synthetic dataset not found. Generating now...")
        gen_data()

    print(f"Loading dataset from: {DATA_PATH}")
    df = pd.read_csv(DATA_PATH)

    X = df[CREDIT_FEATURE_NAMES]
    y = df["default_label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    print(f"Training LightGBM model on {len(X_train)} samples...")
    model = LightGBMCreditModel(random_state=42)
    model.train(X_train, y_train, n_estimators=100, max_depth=4, learning_rate=0.05)

    print("Evaluating model on out-of-sample test split (1,000 samples)...")
    metrics = model.evaluate(X_test, y_test, data_label="SYNTHETIC_PROTOTYPE_DATA")

    print("\n" + "=" * 50)
    print("FINPULSE CREDIT RISK MODEL EVALUATION")
    print("=" * 50)
    print(f"Accuracy:         {metrics.accuracy * 100:.2f}%")
    print(f"Precision:        {metrics.precision * 100:.2f}%")
    print(f"Recall:           {metrics.recall * 100:.2f}%")
    print(f"F1 Score:         {metrics.f1_score * 100:.2f}%")
    print(f"ROC-AUC:          {metrics.roc_auc:.4f}")
    print("\nConfusion Matrix:")
    print(f"  True Negatives:  {metrics.confusion_matrix.true_negative}")
    print(f"  False Positives: {metrics.confusion_matrix.false_positive}")
    print(f"  False Negatives: {metrics.confusion_matrix.false_negative}")
    print(f"  True Positives:  {metrics.confusion_matrix.true_positive}")
    print("=" * 50)

    # Demonstrate a TreeSHAP explanation for a test borrower
    print("\nSHAP Explanation Example (Sample Corporate Case):")
    sample_borrower = CreditFeatures(
        debt_to_equity=1.89,
        current_ratio=1.45,
        interest_coverage=3.20,
        operating_margin=0.18,
        total_assets_m=12_450.0,
        tx_velocity_30m=8.0,
        utility_bill_punctuality=0.92,
        credit_inquiries_last_6m=1,
    )

    evaluation = model.predict(sample_borrower)
    print(f"  Default Probability: {evaluation.default_probability * 100:.2f}%")
    print(f"  Credit Score:        {evaluation.credit_score} / 850")
    print(f"  Rating Tier:         {evaluation.rating_tier} ({evaluation.risk_category} Risk)")
    print(f"  Base Value:          {evaluation.base_value:.4f}")
    print(f"  Top Risk Drivers:    {', '.join(evaluation.top_risk_drivers) or 'None'}")
    print(f"  Top Mitigators:      {', '.join(evaluation.top_risk_mitigators) or 'None'}")

    print("\nTop SHAP Attributions:")
    for attr in evaluation.shap_attributions[:4]:
        print(f"  - {attr.feature_name} = {attr.feature_value:.2f} -> SHAP {attr.shap_value:+.4f} ({attr.impact_direction})")

    # Save trained model artifact
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model.save(MODEL_PATH)
    print(f"\nModel saved successfully to: {MODEL_PATH}")
    print("\n[NOTE]: Results generated on synthetic prototype data for academic viva demonstration.")


if __name__ == "__main__":
    main()
