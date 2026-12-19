import pandas as pd

# Load original Azure source files
source_actual = pd.read_csv(
    "data/raw/azure/EA-Cost-Actual.csv",
    low_memory=False
)

source_amortized = pd.read_csv(
    "data/raw/azure/EA-Cost-Amortized.csv",
    low_memory=False
)

# Load normalized files
actual = pd.read_parquet(
    "data/processed/azure_actual_focus_normalized.parquet"
)

amortized = pd.read_parquet(
    "data/processed/azure_amortized_focus_normalized.parquet"
)

print("PRICING FIELD NORMALIZATION VALIDATION")
print("======================================")

# Actual dataset validation
print("\nAZURE ACTUAL")

print(
    "PricingQuantity matches:",
    actual["PricingQuantity"].equals(
        source_actual["Quantity"]
    )
)

print(
    "PricingUnit matches:",
    actual["PricingUnit"].equals(
        source_actual["UnitOfMeasure"]
    )
)

# Amortized dataset validation
print("\nAZURE AMORTIZED")

print(
    "PricingQuantity matches:",
    amortized["PricingQuantity"].equals(
        source_amortized["Quantity"]
    )
)

print(
    "PricingUnit matches:",
    amortized["PricingUnit"].equals(
        source_amortized["UnitOfMeasure"]
    )
)