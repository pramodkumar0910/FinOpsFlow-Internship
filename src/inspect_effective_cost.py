import pandas as pd

ACTUAL_FILE = "data/processed/azure_cost_actual.parquet"
AMORTIZED_FILE = "data/raw/azure/EA-Cost-Amortized.csv"
# Load Azure Actual Cost dataset
actual = pd.read_parquet(ACTUAL_FILE)

# Load Azure Amortized Cost dataset
amortized = pd.read_csv(AMORTIZED_FILE, low_memory=False)
# Convert Date columns to the same datetime format
actual["Date"] = pd.to_datetime(actual["Date"])

amortized["Date"] = pd.to_datetime(
    amortized["Date"],
    format="%m/%d/%Y"
)

print("ACTUAL DATASET")
print("================")
print("Rows:", len(actual))
print("Columns:", len(actual.columns))

print("\nAMORTIZED DATASET")
print("==================")
print("Rows:", len(amortized))
print("Columns:", len(amortized.columns))
print("\nCOST COMPARISON")
print("================")

actual_total = actual["CostInBillingCurrency"].sum()

amortized_total = amortized["CostInBillingCurrency"].sum()

print(f"Actual Cost: ${actual_total:,.2f}")
print(f"Amortized Cost: ${amortized_total:,.2f}")

print(f"Difference: ${amortized_total - actual_total:,.2f}")
print("\nACTUAL COST BY PRICING MODEL")
print("============================")

print(
    actual.groupby("PricingModel")["CostInBillingCurrency"]
    .agg(["count", "sum"])
)

print("\nAMORTIZED COST BY PRICING MODEL")
print("================================")

print(
    amortized.groupby("PricingModel")["CostInBillingCurrency"]
    .agg(["count", "sum"])
)
print("\nAMORTIZED CHARGE TYPE ANALYSIS")
print("==============================")

print(
    amortized.groupby("ChargeType")["CostInBillingCurrency"]
    .agg(["count", "sum"])
)

print("\nCHARGE TYPE AND PRICING MODEL")
print("=============================")

print(
    amortized.groupby(
        ["ChargeType", "PricingModel"]
    )["CostInBillingCurrency"]
    .agg(["count", "sum"])
)
print("\nPOTENTIAL MATCHING COLUMNS")
print("==========================")

for column in actual.columns:

    if column in amortized.columns:

        print(
            column,
            "| Actual unique:",
            actual[column].nunique(),
            "| Amortized unique:",
            amortized[column].nunique()
        )
print("\nCOMPOSITE KEY DUPLICATE ANALYSIS")
print("================================")

matching_columns = [
    "Date",
    "SubscriptionId",
    "ResourceId",
    "MeterId",
    "ChargeType",
    "PricingModel"
]

print("\nACTUAL DATASET")
print("Total records:", len(actual))
print(
    "Duplicate composite keys:",
    actual.duplicated(subset=matching_columns).sum()
)

print("\nAMORTIZED DATASET")
print("Total records:", len(amortized))
print(
    "Duplicate composite keys:",
    amortized.duplicated(subset=matching_columns).sum()
)
print("\nAGGREGATED COST COMPARISON")
print("==========================")

matching_columns = [
    "Date",
    "SubscriptionId",
    "ResourceId",
    "MeterId",
    "ChargeType",
    "PricingModel"
]

actual_grouped = (
    actual.groupby(matching_columns, dropna=False)
    ["CostInBillingCurrency"]
    .sum()
    .reset_index()
)

amortized_grouped = (
    amortized.groupby(matching_columns, dropna=False)
    ["CostInBillingCurrency"]
    .sum()
    .reset_index()
)

print("Actual aggregated records:", len(actual_grouped))
print("Amortized aggregated records:", len(amortized_grouped))

print(
    "Actual grouped cost:",
    actual_grouped["CostInBillingCurrency"].sum()
)

print(
    "Amortized grouped cost:",
    amortized_grouped["CostInBillingCurrency"].sum()
)
print("\nAGGREGATED RECORD MATCHING")
print("==========================")

comparison = actual_grouped.merge(
    amortized_grouped,
    on=matching_columns,
    how="outer",
    suffixes=("_actual", "_amortized"),
    indicator=True,
    validate="one_to_one"
)

print("\nMatching status:")
print(comparison["_merge"].value_counts())

print("\nTotal comparison records:", len(comparison))
print("\nUNMATCHED ACTUAL RECORDS")
print("=========================")

print(
    comparison[comparison["_merge"] == "left_only"][
        matching_columns + [
            "CostInBillingCurrency_actual"
        ]
    ].to_string(index=False)
)

print("\nUNMATCHED AMORTIZED RECORDS")
print("===========================")

print(
    comparison[comparison["_merge"] == "right_only"][
        matching_columns + [
            "CostInBillingCurrency_amortized"
        ]
    ].to_string(index=False)
)
print("\nACTUAL RESERVATION PURCHASE")
print("===========================")

reservation = actual[
    actual["ChargeType"] == "Purchase"
]

print(
    reservation[
        [
            "Date",
            "ProductName",
            "ChargeType",
            "PricingModel",
            "CostInBillingCurrency",
            "ResourceId",
            "ReservationId"
        ]
    ].to_string(index=False)
)
print("\nRESERVATION IN AMORTIZED DATASET")
print("================================")

reservation_id = "76a36095-1eca-48ac-a578-c4ce775edeaa"

amortized_reservation = amortized[
    amortized["ReservationId"].astype(str).str.contains(
        reservation_id,
        na=False
    )
]

print("Matching records:", len(amortized_reservation))

print(
    amortized_reservation[
        [
            "Date",
            "ProductName",
            "ChargeType",
            "PricingModel",
            "CostInBillingCurrency",
            "EffectivePrice",
            "ReservationId"
        ]
    ].to_string(index=False)
)

print(
    "\nTotal amortized reservation cost:",
    amortized_reservation["CostInBillingCurrency"].sum()
)