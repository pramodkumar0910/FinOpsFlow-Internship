import pandas as pd

FILES = {
    "AWS": "data/processed/aws_focus_normalized.parquet",
    "Azure Actual": "data/processed/azure_actual_focus_normalized.parquet",
    "Azure Amortized": "data/processed/azure_amortized_focus_normalized.parquet"
}

for name, file_path in FILES.items():
    df = pd.read_parquet(file_path)

    print(f"\n{name}")
    print("=" * 40)

    print("Rows:", len(df))
    print("Columns:", len(df.columns))

    print("\nAdditional fields:")
    for column in [
        "ConsumedQuantity",
        "ConsumedUnit",
        "SubAccountId",
        "SubAccountName",
        "x_ResourceGroupName",
        "x_SkuMeterId",
        "x_SkuMeterName",
        "x_SkuMeterSubcategory"
    ]:
        print(f"{column}: {column in df.columns}")
    # Verify Azure additional field values.
actual = pd.read_parquet(
    "data/processed/azure_actual_focus_normalized.parquet"
)

amortized = pd.read_parquet(
    "data/processed/azure_amortized_focus_normalized.parquet"
)

print("\nAZURE ADDITIONAL FIELD VALIDATION")
print("=" * 45)

checks = {
    "ConsumedQuantity": "Quantity",
    "ConsumedUnit": "UnitOfMeasure",
    "SubAccountName": "SubscriptionName",
    "x_ResourceGroupName": "ResourceGroup",
    "x_SkuMeterId": "MeterId",
    "x_SkuMeterName": "MeterName",
    "x_SkuMeterSubcategory": "MeterSubCategory"
}

source_actual = pd.read_csv(
    "data/raw/azure/EA-Cost-Actual.csv",
    low_memory=False
)

source_amortized = pd.read_csv(
    "data/raw/azure/EA-Cost-Amortized.csv",
    low_memory=False
)

for normalized_field, source_field in checks.items():
    actual_match = actual[normalized_field].equals(
        source_actual[source_field]
    )

    amortized_match = amortized[normalized_field].equals(
        source_amortized[source_field]
    )

    print(f"\n{normalized_field}")
    print("Actual matches source:", actual_match)
    print("Amortized matches source:", amortized_match)
print("\nSUBACCOUNT ID VALIDATION")
print("========================")

def expected_subaccount_ids(source):
    ids = source["SubscriptionId"].astype("string")

    return ids.map(
        lambda value: (
            f"/subscriptions/{value}"
            if pd.notna(value)
            else pd.NA
        )
    ).reset_index(drop=True)


actual_expected = expected_subaccount_ids(source_actual)
amortized_expected = expected_subaccount_ids(source_amortized)

actual_match = actual["SubAccountId"].astype("string").reset_index(drop=True).equals(
    actual_expected
)

amortized_match = amortized["SubAccountId"].astype("string").reset_index(drop=True).equals(
    amortized_expected
)

print("Actual SubAccountId matches:", actual_match)
print("Amortized SubAccountId matches:", amortized_match)
print("\nSUBACCOUNT ID MISMATCH INVESTIGATION")
print("====================================")

expected_ids = (
    "/subscriptions/" +
    source_amortized["SubscriptionId"].astype(str)
)

mismatch = (
    amortized["SubAccountId"].reset_index(drop=True)
    != expected_ids.reset_index(drop=True)
)

print("Mismatched records:", mismatch.sum())

print("\nMismatched source records:")

print(
    source_amortized.loc[
        mismatch,
        ["Date", "SubscriptionId", "ChargeType", "PricingModel"]
    ].head(25).to_string(index=False)
)

print("\nNormalized SubAccountId values:")

print(
    amortized.loc[
        mismatch,
        ["SubAccountId"]
    ].head(25).to_string(index=False)
)