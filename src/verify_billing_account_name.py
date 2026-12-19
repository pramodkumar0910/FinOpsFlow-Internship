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

# Load normalized Parquet files
actual = pd.read_parquet(
    "data/processed/azure_actual_focus_normalized.parquet"
)

amortized = pd.read_parquet(
    "data/processed/azure_amortized_focus_normalized.parquet"
)

print("BILLING ACCOUNT NAME VALIDATION")
print("================================")

print("\nAZURE ACTUAL")

print(
    "BillingAccountName matches:",
    actual["BillingAccountName"].equals(
        source_actual["BillingAccountName"]
    )
)

print("\nAZURE AMORTIZED")

print(
    "BillingAccountName matches:",
    amortized["BillingAccountName"].equals(
        source_amortized["BillingAccountName"]
    )
)

print("\nUnique Billing Account Names:")
print(actual["BillingAccountName"].unique())