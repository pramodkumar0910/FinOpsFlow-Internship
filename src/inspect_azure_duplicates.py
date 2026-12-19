import pandas as pd

SOURCE_FILE = "data/processed/azure_cost_actual.parquet"
NORMALIZED_FILE = "data/processed/azure_actual_focus_normalized.parquet"

source = pd.read_parquet(SOURCE_FILE)
normalized = pd.read_parquet(NORMALIZED_FILE)

# Find duplicate normalized records.
duplicate_mask = normalized.duplicated(keep=False)

# Get corresponding original source records.
source_duplicates = source.loc[duplicate_mask].copy()

print("SOURCE COLUMN DIFFERENCE ANALYSIS")
print("=================================")

# Columns already represented in normalized data.
normalized_source_columns = [
    "BillingAccountId",
    "CostInBillingCurrency",
    "BillingCurrencyCode",
    "BillingPeriodStartDate",
    "BillingPeriodEndDate",
    "Date",
    "ProductName",
    "MeterCategory",
    "ResourceLocation",
    "ResourceId",
    "ResourceName",
    "PublisherName",
    "ChargeType"
]

print("\nOriginal columns not directly represented:")
missing_columns = [
    column for column in source.columns
    if column not in normalized_source_columns
]

print(missing_columns)

print("\nNumber of original records involved:", len(source_duplicates))

print("\nDistinct values in selected omitted columns:")

columns_to_check = [
    "MeterId",
    "MeterName",
    "MeterSubCategory",
    "Quantity",
    "UnitOfMeasure",
    "PricingModel",
    "EffectivePrice",
    "UnitPrice",
    "ReservationId",
    "benefitId"
]

for column in columns_to_check:
    if column in source_duplicates.columns:
        print(
            f"{column}:",
            source_duplicates[column].nunique(dropna=False)
        )

print("\nSample original source records:")
print(
    source_duplicates[columns_to_check]
    .head(10)
    .to_string(index=False)
)
