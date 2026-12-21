
import pandas as pd

files = {
    "AWS": "data/processed/aws_focus_normalized.parquet",
    "Azure Actual": "data/processed/azure_actual_focus_normalized.parquet",
    "Azure Amortized": "data/processed/azure_amortized_focus_normalized.parquet"
}

mandatory_columns = [
    "BilledCost",
    "BillingAccountId",
    "BillingAccountName",
    "BillingCurrency",
    "BillingPeriodEnd",
    "BillingPeriodStart",
    "ChargeCategory",
    "ChargeClass",
    "ChargeDescription",
    "ChargePeriodEnd",
    "ChargePeriodStart",
    "ContractedCost",
    "EffectiveCost",
    "InvoiceIssuer",
    "ListCost",
    "PricingQuantity",
    "PricingUnit",
    "Provider",
    "Publisher",
    "ServiceCategory",
    "ServiceName"
]

conditional_columns = [
    "CommitmentDiscountCategory",
    "CommitmentDiscountId",
    "CommitmentDiscountName",
    "CommitmentDiscountStatus",
    "CommitmentDiscountType",
    "ConsumedQuantity",
    "ConsumedUnit",
    "ContractedUnitPrice",
    "ListUnitPrice",
    "PricingCategory",
    "RegionId",
    "RegionName",
    "ResourceId",
    "ResourceName",
    "ResourceType",
    "SkuId",
    "SkuPriceId",
    "SubAccountId",
    "SubAccountName",
    "Tags"
]

recommended_columns = [
    "AvailabilityZone",
    "ChargeFrequency"
]

focus_columns = (
    mandatory_columns
    + conditional_columns
    + recommended_columns
)

for dataset_name, path in files.items():

    df = pd.read_parquet(path)

    print(f"\n{dataset_name}")
    print("=" * 75)

    present_count = 0
    missing_count = 0

    for column in focus_columns:

        if column in df.columns:
            status = "PRESENT"
            present_count += 1
        else:
            status = "MISSING"
            missing_count += 1

        if column in mandatory_columns:
            requirement = "MANDATORY"
        elif column in conditional_columns:
            requirement = "CONDITIONAL"
        else:
            requirement = "RECOMMENDED"

        print(f"{column:<30} {requirement:<15} {status}")

    print("\nColumn coverage:")
    print(f"Total FOCUS columns: {len(focus_columns)}")
    print(f"Present: {present_count}")
    print(f"Missing: {missing_count}")
