
import pandas as pd

FILE_PATH = "data/raw/azure/EA-Cost-FOCUS_1.0.csv"

focus = pd.read_csv(FILE_PATH, low_memory=False)

print("MICROSOFT FOCUS REFERENCE DATA")
print("==============================")

print("Rows:", len(focus))
print("Columns:", len(focus.columns))

print("\nAvailable columns:")
print(focus.columns.tolist())

print("\nCost column totals:")

for column in ["BilledCost", "EffectiveCost"]:
    if column in focus.columns:
        print(column, "=", focus[column].sum())

print("\nChargeCategory distribution:")

if "ChargeCategory" in focus.columns:
    print(focus["ChargeCategory"].value_counts(dropna=False))

print("\nServiceCategory distribution:")

if "ServiceCategory" in focus.columns:
    print(focus["ServiceCategory"].value_counts(dropna=False))

print("\nSavings Plan-related records:")

if "ChargeDescription" in focus.columns:
    savings = focus[
        focus["ChargeDescription"].astype(str).str.contains(
            "savings plan",
            case=False,
            na=False
        )
    ]

    print("Matching records:", len(savings))

    print(savings.head(10).to_string(index=False))

print("\nCOMMITMENT DISCOUNT ANALYSIS")
print("=============================")

commitment_columns = [
    "CommitmentDiscountCategory",
    "CommitmentDiscountId",
    "CommitmentDiscountName",
    "CommitmentDiscountStatus",
    "CommitmentDiscountType"
]

for column in commitment_columns:
    if column in focus.columns:
        print(f"\n{column}:")
        print(focus[column].value_counts(dropna=False).head(15))

print("\nRECORDS WITH COMMITMENT INFORMATION")
print("===================================")

commitment_records = focus[
    focus["CommitmentDiscountId"].notna()
]

print("Matching records:", len(commitment_records))

print(
    commitment_records[
        [
            "ChargeCategory",
            "ServiceCategory",
            "ServiceName",
            "EffectiveCost",
            "BilledCost",
            "CommitmentDiscountCategory",
            "CommitmentDiscountName",
            "CommitmentDiscountType"
        ]
    ].head(15).to_string(index=False)
)

print("\nUNUSED SAVINGS PLAN ANALYSIS")
print("============================")

unused = focus[
    focus["CommitmentDiscountStatus"] == "Unused"
]

print("Unused records:", len(unused))

columns = [
    "ChargeCategory",
    "ChargeDescription",
    "ServiceCategory",
    "ServiceName",
    "BilledCost",
    "EffectiveCost",
    "CommitmentDiscountCategory",
    "CommitmentDiscountType",
    "CommitmentDiscountStatus",
    "CommitmentDiscountName",
    "CommitmentDiscountId"
]

print(unused[columns].to_string(index=False))

print("\nUNUSED COST TOTALS")
print("BilledCost:", unused["BilledCost"].sum())
print("EffectiveCost:", unused["EffectiveCost"].sum())

print("\nUNUSED SAVINGS PLAN SOURCE DETAILS")
print("==================================")

source_file = "data/raw/azure/EA-Cost-Amortized.csv"

azure_source = pd.read_csv(source_file, low_memory=False)

unused_source = azure_source[
    (azure_source["ChargeType"] == "UnusedSavingsPlan")
]

columns = [
    "Date",
    "ProductName",
    "MeterCategory",
    "ChargeType",
    "PricingModel",
    "CostInBillingCurrency",
    "Quantity",
    "ResourceId",
    "benefitId",
    "benefitName"
]

print("Source records:", len(unused_source))
print(unused_source[columns].to_string(index=False))

print("\nFOCUS REFERENCE: IMPORTANT FIELD CHECK")
print("======================================")

fields_to_check = [
    "SkuId",
    "SkuPriceId",
    "ChargeDescription",
    "ConsumedQuantity",
    "ConsumedUnit",
    "ContractedUnitPrice",
    "PricingCategory",
    "SubAccountId",
    "SubAccountName",
    "CommitmentDiscountId",
    "CommitmentDiscountName",
    "CommitmentDiscountType",
    "CommitmentDiscountStatus",
    "x_ResourceGroupName",
    "x_SkuMeterId",
    "x_SkuMeterName",
    "x_SkuMeterSubcategory"
]

for field in fields_to_check:
    if field in focus.columns:
        print(f"\n{field}")
        print("Non-null records:", focus[field].notna().sum())
        print("Unique values:", focus[field].nunique(dropna=True))
        print("Sample values:")
        print(focus[field].dropna().head(3).tolist())
    else:
        print(f"\n{field}: NOT AVAILABLE")
