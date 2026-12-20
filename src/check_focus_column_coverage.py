
import pandas as pd

files = {
    "AWS": "data/processed/aws_focus_normalized.parquet",
    "Azure Actual": "data/processed/azure_actual_focus_normalized.parquet",
    "Azure Amortized": "data/processed/azure_amortized_focus_normalized.parquet"
}

focus_columns = [
    "AvailabilityZone",
    "BilledCost",
    "BillingAccountId",
    "BillingAccountName",
    "BillingCurrency",
    "BillingPeriodEnd",
    "BillingPeriodStart",
    "ChargeCategory",
    "ChargeClass",
    "ChargeDescription",
    "ChargeFrequency",
    "ChargePeriodEnd",
    "ChargePeriodStart",
    "CommitmentDiscountCategory",
    "CommitmentDiscountId",
    "CommitmentDiscountName",
    "CommitmentDiscountStatus",
    "CommitmentDiscountType",
    "ConsumedQuantity",
    "ConsumedUnit",
    "ContractedCost",
    "ContractedUnitPrice",
    "EffectiveCost",
    "EffectivePrice",
    "InvoiceIssuerName",
    "ListCost",
    "ListUnitPrice",
    "PricingCategory",
    "PricingQuantity",
    "PricingUnit",
    "ProviderName",
    "Publisher",
    "RegionId",
    "RegionName",
    "ResourceId",
    "ResourceName",
    "ResourceType",
    "ServiceCategory",
    "ServiceName",
    "SkuId",
    "SkuPriceId",
    "SubAccountId",
    "SubAccountName"
]

for dataset_name, path in files.items():
    df = pd.read_parquet(path)

    print(f"\n{dataset_name}")
    print("=" * 65)

    for column in focus_columns:
        status = "PRESENT" if column in df.columns else "MISSING"
        print(f"{column:<30} {status}")
