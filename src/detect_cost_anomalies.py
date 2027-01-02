
"""
FinOpsFlow - Cloud Cost Anomaly Detection

Detects unusual resource-level daily cloud spending
using provider-specific Isolation Forest models.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


# --------------------------------------------------
# Project paths and configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "resource_daily_costs.parquet"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

ANOMALY_OUTPUT_FILE = (
    OUTPUT_DIR / "resource_cost_anomalies.parquet"
)

CONTAMINATION = 0.02
RANDOM_STATE = 42


# --------------------------------------------------
# 1. Load resource-level cost data
# --------------------------------------------------

def load_resource_costs():
    """Load and validate resource-level daily cost data."""

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Resource cost dataset not found: {DATA_FILE}"
        )

    df = pd.read_parquet(DATA_FILE)

    required_columns = [
        "Provider",
        "ResourceId",
        "BillingDate",
        "DailyEffectiveCost",
        "BillingRecords",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df["BillingDate"] = pd.to_datetime(
        df["BillingDate"]
    )

    return df


# --------------------------------------------------
# 2. Prepare anomaly-detection features
# --------------------------------------------------

def prepare_anomaly_features(df):
    """Prepare identifiable positive-spend records."""

    positive_costs = df[
        (df["DailyEffectiveCost"] > 0)
        & (df["ResourceId"].notna())
        & (
            df["ResourceId"]
            .astype(str)
            .str.strip()
            .str.upper() != "NULL"
        )
        & (
            df["ResourceId"]
            .astype(str)
            .str.strip() != ""
        )
    ].copy()

    positive_costs = positive_costs.sort_values(
        [
            "Provider",
            "ResourceId",
            "BillingDate",
        ]
    )

    # Log transformations reduce the influence of
    # extremely large values.

    positive_costs["LogDailyCost"] = np.log1p(
        positive_costs["DailyEffectiveCost"]
    )

    positive_costs["LogBillingRecords"] = np.log1p(
        positive_costs["BillingRecords"]
    )

    # Calculate historical median using previous
    # positive-spend observations only.

    positive_costs["HistoricalMedianCost"] = (
        positive_costs.groupby(
            ["Provider", "ResourceId"]
        )["DailyEffectiveCost"]
        .transform(
            lambda values: (
                values.shift()
                .expanding(min_periods=3)
                .median()
            )
        )
    )

    positive_costs["CostToHistoricalMedian"] = (
        positive_costs["DailyEffectiveCost"]
        / positive_costs["HistoricalMedianCost"]
    )

    return positive_costs


# --------------------------------------------------
# 3. Detect resource-level cost anomalies
# --------------------------------------------------

def detect_anomalies(features):
    """
    Train separate Isolation Forest models.

    Only records with sufficient historical baselines
    are included in the primary resource-spike model.
    """

    results = []

    for provider, provider_data in features.groupby(
        "Provider"
    ):

        provider_data = provider_data.copy()

        # Separate records with sufficient history.

        eligible = provider_data[
            provider_data["HistoricalMedianCost"].notna()
        ].copy()

        # Keep cold-start records in the output but
        # do not classify them as confirmed model anomalies.

        cold_start = provider_data[
            provider_data["HistoricalMedianCost"].isna()
        ].copy()

        cold_start["AnomalyPrediction"] = 0
        cold_start["AnomalyScore"] = np.nan
        cold_start["DetectionStatus"] = "INSUFFICIENT_HISTORY"

        if len(eligible) < 10:
            eligible["AnomalyPrediction"] = 0
            eligible["AnomalyScore"] = np.nan
            eligible["DetectionStatus"] = "INSUFFICIENT_DATA"

            results.extend([
                eligible,
                cold_start,
            ])

            print(
                f"\n{provider}: Insufficient eligible records "
                "for model training."
            )

            continue

        # Numerical features for Isolation Forest.

        model_features = pd.DataFrame({
            "LogDailyCost": eligible["LogDailyCost"],
            "LogBillingRecords": eligible["LogBillingRecords"],
            "LogCostToHistoricalMedian": np.log1p(
                eligible["CostToHistoricalMedian"].clip(
                    lower=0
                )
            ),
        })

        # Train provider-specific model.

        model = IsolationForest(
            n_estimators=100,
            contamination=CONTAMINATION,
            random_state=RANDOM_STATE,
        )

        predictions = model.fit_predict(
            model_features
        )

        eligible["AnomalyPrediction"] = predictions

        eligible["AnomalyScore"] = (
            model.decision_function(model_features)
        )

        eligible["DetectionStatus"] = np.where(
            predictions == -1,
            "POTENTIAL_ANOMALY",
            "NORMAL",
        )

        results.extend([
            eligible,
            cold_start,
        ])

        print(f"\n{provider} model trained successfully!")

        print(
            "Eligible records:",
            len(eligible)
        )

        print(
            "Potential anomalies:",
            (predictions == -1).sum()
        )

        print(
            "Normal records:",
            (predictions == 1).sum()
        )

        print(
            "Insufficient-history records:",
            len(cold_start)
        )

    return pd.concat(
        results,
        ignore_index=True,
    )


# --------------------------------------------------
# 4. Validate anomaly results
# --------------------------------------------------

def validate_anomalies(results):
    """Summarize potential anomalies and cost increases."""

    flagged = results[
        results["DetectionStatus"] == "POTENTIAL_ANOMALY"
    ].copy()

    flagged["CostIncreaseRatio"] = (
        flagged["DailyEffectiveCost"]
        / flagged["HistoricalMedianCost"]
    )

    print("\n========== ANOMALY VALIDATION ==========")

    print(
        "\nTotal potential anomalies:",
        len(flagged)
    )

    print("\nPotential anomalies by provider:")

    print(
        flagged.groupby("Provider").size()
    )

    print(
        "\nTop 15 potential anomalies by cost increase:"
    )

    if not flagged.empty:
        print(
            flagged[
                [
                    "Provider",
                    "ResourceId",
                    "BillingDate",
                    "DailyEffectiveCost",
                    "HistoricalMedianCost",
                    "CostIncreaseRatio",
                    "AnomalyScore",
                ]
            ]
            .sort_values(
                "CostIncreaseRatio",
                ascending=False,
            )
            .head(15)
            .to_string(index=False)
        )

    print("\nDetection status summary:")

    print(
        results.groupby(
            ["Provider", "DetectionStatus"]
        ).size()
    )

    return flagged


# --------------------------------------------------
# 5. Save anomaly results
# --------------------------------------------------

def save_anomaly_results(results):
    """Save anomaly results for future webhook integration."""

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    results.to_parquet(
        ANOMALY_OUTPUT_FILE,
        index=False,
    )

    print("\nAnomaly results saved successfully!")

    print(
        "Output file:",
        ANOMALY_OUTPUT_FILE,
    )

    print(
        "Total saved records:",
        len(results),
    )


# --------------------------------------------------
# Main execution
# --------------------------------------------------

if __name__ == "__main__":

    print("Starting FinOpsFlow anomaly detection...")

    # Load source data.
    costs = load_resource_costs()

    print(
        f"\nSource records loaded: {len(costs):,}"
    )

    # Prepare model features.
    features = prepare_anomaly_features(costs)

    print(
        f"Identifiable positive-spend records: "
        f"{len(features):,}"
    )

    # Train Isolation Forest models.
    anomaly_results = detect_anomalies(
        features
    )

    # Validate detected anomalies.
    validate_anomalies(
        anomaly_results
    )

    # Save results for Day 3 webhook integration.
    save_anomaly_results(
        anomaly_results
    )

    print("\nAnomaly detection process completed.")
