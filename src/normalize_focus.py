
import pandas as pd

from focus_mapping import (
    CHARGE_CATEGORY_MAPPING,
    SERVICE_CATEGORY_MAPPING
)

AWS_FILE = "data/processed/aws_cur_sample.parquet"
AZURE_FILE = "data/processed/azure_cost_actual.parquet"


def load_billing_data():
    """Load AWS, Azure Actual, and Azure Amortized billing data."""

    aws = pd.read_parquet(AWS_FILE)
    azure = pd.read_parquet(AZURE_FILE)

    amortized = pd.read_csv(
        "data/raw/azure/EA-Cost-Amortized.csv",
        low_memory=False
    )

    print("AWS records loaded:", len(aws))
    print("Azure Actual records loaded:", len(azure))
    print("Azure Amortized records loaded:", len(amortized))

    return aws, azure, amortized


def normalize_aws(aws):
    """Convert AWS billing columns into common FOCUS-style columns."""

    focus_aws = pd.DataFrame(index=aws.index)

    focus_aws["Provider"] = "AWS"
    focus_aws["Publisher"] = None
    focus_aws["BillingAccountId"] = aws["lineItem/UsageAccountId"]
    focus_aws["BilledCost"] = aws["lineItem/UnblendedCost"]

    # Provisional mapping for our synthetic Usage-only dataset.
    focus_aws["EffectiveCost"] = aws["lineItem/UnblendedCost"]

    focus_aws["BillingCurrency"] = aws["lineItem/CurrencyCode"]
    focus_aws["BillingPeriodStart"] = aws["bill/BillingPeriodStartDate"]
    focus_aws["BillingPeriodEnd"] = aws["bill/BillingPeriodEndDate"]
    focus_aws["ChargePeriodStart"] = aws["lineItem/UsageStartDate"]
    focus_aws["ChargePeriodEnd"] = aws["lineItem/UsageEndDate"]
    focus_aws["ServiceName"] = aws["product/ProductName"]

    focus_aws["ServiceCategory"] = (
        aws["lineItem/ProductCode"].map(SERVICE_CATEGORY_MAPPING["aws"])
    )

    focus_aws["ChargeCategory"] = (
        aws["lineItem/LineItemType"].map({"Usage": "Usage"})
    )

    focus_aws["RegionId"] = aws["product/region"]
    focus_aws["ResourceId"] = None
    focus_aws["ResourceName"] = None

    return focus_aws


def normalize_azure(azure):
    """Normalize Azure Actual Cost data."""

    focus_azure = pd.DataFrame(index=azure.index)

    focus_azure["Provider"] = "Microsoft"
    focus_azure["Publisher"] = azure["PublisherName"]
    focus_azure["BillingAccountId"] = azure["BillingAccountId"]
    focus_azure["BilledCost"] = azure["CostInBillingCurrency"]
    focus_azure["BillingCurrency"] = azure["BillingCurrencyCode"]
    focus_azure["BillingPeriodStart"] = azure["BillingPeriodStartDate"]
    focus_azure["BillingPeriodEnd"] = azure["BillingPeriodEndDate"]

    focus_azure["ChargePeriodStart"] = pd.to_datetime(
        azure["Date"],
        format="%m/%d/%Y"
    )

    focus_azure["ChargePeriodEnd"] = None
    focus_azure["ServiceName"] = azure["ProductName"]

    focus_azure["ServiceCategory"] = (
        azure["MeterCategory"].map(SERVICE_CATEGORY_MAPPING["azure"])
    )

    focus_azure["ChargeCategory"] = (
        azure["ChargeType"].map(CHARGE_CATEGORY_MAPPING["azure"])
    )

    focus_azure["RegionId"] = azure["ResourceLocation"]
    focus_azure["ResourceId"] = azure["ResourceId"]
    focus_azure["ResourceName"] = azure["ResourceName"]

    return focus_azure


def normalize_azure_amortized(amortized):
    """Normalize Azure Amortized Cost data."""

    focus_azure_amortized = pd.DataFrame(index=amortized.index)

    focus_azure_amortized["Provider"] = "Microsoft"
    focus_azure_amortized["Publisher"] = amortized["PublisherName"]

    focus_azure_amortized["BillingAccountId"] = (
        amortized["BillingAccountId"]
    )

    focus_azure_amortized["EffectiveCost"] = (
        amortized["CostInBillingCurrency"]
    )

    # No reliable record-level BilledCost mapping is established.
    focus_azure_amortized["BilledCost"] = None

    focus_azure_amortized["BillingCurrency"] = (
        amortized["BillingCurrencyCode"]
    )

    focus_azure_amortized["BillingPeriodStart"] = (
        amortized["BillingPeriodStartDate"]
    )

    focus_azure_amortized["BillingPeriodEnd"] = (
        amortized["BillingPeriodEndDate"]
    )

    focus_azure_amortized["ChargePeriodStart"] = pd.to_datetime(
        amortized["Date"],
        format="%m/%d/%Y"
    )

    focus_azure_amortized["ChargePeriodEnd"] = None

    # Map service name and category.
    focus_azure_amortized["ServiceName"] = amortized["ProductName"]

    focus_azure_amortized["ServiceCategory"] = (
        amortized["MeterCategory"].map(
            SERVICE_CATEGORY_MAPPING["azure"]
        )
    )

    # Identify unused Savings Plan records.
    unused_savings_plan = (
        (amortized["ChargeType"] == "UnusedSavingsPlan")
        & (amortized["PricingModel"] == "SavingsPlan")
    )

    # Correct the 19 unused Savings Plan records
    # using the Microsoft FOCUS reference dataset.
    focus_azure_amortized.loc[
        unused_savings_plan, "ServiceName"
    ] = "Azure Savings Plan for Compute"

    focus_azure_amortized.loc[
        unused_savings_plan, "ServiceCategory"
    ] = "Compute"

    # Map ChargeCategory.
    focus_azure_amortized["ChargeCategory"] = (
        amortized["ChargeType"].map(
            CHARGE_CATEGORY_MAPPING["azure"]
        )
    )

    # Preserve commitment discount information.
    focus_azure_amortized["CommitmentDiscountId"] = (
        amortized["benefitId"].combine_first(
            amortized["ReservationId"]
        )
    )

    focus_azure_amortized["CommitmentDiscountName"] = (
        amortized["benefitName"].combine_first(
            amortized["ReservationName"]
        )
    )

    focus_azure_amortized["CommitmentDiscountType"] = (
        amortized["PricingModel"].where(
            amortized["PricingModel"].isin(
                ["Reservation", "SavingsPlan"]
            )
        )
    )

    focus_azure_amortized["CommitmentDiscountCategory"] = (
        focus_azure_amortized["CommitmentDiscountType"].map({
            "Reservation": "Usage",
            "SavingsPlan": "Spend"
        })
    )

    # Derive Unused only for records identified by ChargeType.
    focus_azure_amortized["CommitmentDiscountStatus"] = None

    focus_azure_amortized.loc[
        unused_savings_plan, "CommitmentDiscountStatus"
    ] = "Unused"

    focus_azure_amortized["RegionId"] = (
        amortized["ResourceLocation"]
    )

    focus_azure_amortized["ResourceId"] = (
        amortized["ResourceId"]
    )

    focus_azure_amortized["ResourceName"] = (
        amortized["ResourceName"]
    )

    return focus_azure_amortized


if __name__ == "__main__":

    # Step 1: Load source billing data.
    aws, azure, amortized = load_billing_data()

    # Step 2: Normalize all three datasets.
    focus_aws = normalize_aws(aws)
    focus_azure = normalize_azure(azure)
    focus_azure_amortized = normalize_azure_amortized(amortized)

    # Step 3: Verify unused Savings Plan normalization.
    print("\nUNUSED SAVINGS PLAN NORMALIZATION CHECK")
    print("========================================")

    unused_records = focus_azure_amortized[
        amortized["ChargeType"] == "UnusedSavingsPlan"
    ]

    print("Number of records:", len(unused_records))

    columns_to_check = [
        "ServiceName",
        "ServiceCategory",
        "ChargeCategory",
        "CommitmentDiscountType",
        "CommitmentDiscountStatus",
        "EffectiveCost"
    ]

    print("\nNormalized records:")
    print(unused_records[columns_to_check].to_string(index=False))

    print("\nValidation results:")

    print(
        "Correct ServiceName:",
        (unused_records["ServiceName"] == "Azure Savings Plan for Compute").all()
    )

    print(
        "Correct ServiceCategory:",
        (unused_records["ServiceCategory"] == "Compute").all()
    )

    print(
        "Correct ChargeCategory:",
        (unused_records["ChargeCategory"] == "Usage").all()
    )

    print(
        "Correct CommitmentDiscountType:",
        (unused_records["CommitmentDiscountType"] == "SavingsPlan").all()
    )

    print(
        "Correct CommitmentDiscountStatus:",
        (unused_records["CommitmentDiscountStatus"] == "Unused").all()
    )

    print("Total EffectiveCost:", unused_records["EffectiveCost"].sum())

    # Step 4: Inspect unmapped Azure Amortized values.
    print("\nUNMAPPED AZURE AMORTIZED VALUES")
    print("================================")

    print("\nOriginal ChargeType values:")
    print(
        amortized.loc[
            focus_azure_amortized["ChargeCategory"].isnull(),
            "ChargeType"
        ].value_counts(dropna=False)
    )

    print("\nOriginal MeterCategory values:")
    print(
        amortized.loc[
            focus_azure_amortized["ServiceCategory"].isnull(),
            "MeterCategory"
        ].value_counts(dropna=False)
    )

    # Step 5: Inspect unmapped record details.
    print("\nUNMAPPED RECORD DETAILS")
    print("=======================")

    unmapped_records = amortized[
        focus_azure_amortized["ChargeCategory"].isnull()
    ]

    columns_to_inspect = [
        "Date",
        "ProductName",
        "ChargeType",
        "PricingModel",
        "CostInBillingCurrency",
        "Quantity",
        "ResourceId",
        "benefitName"
    ]

    print(
        unmapped_records[columns_to_inspect].to_string(index=False)
    )

    # Step 6: Combine AWS and Azure Actual data only.
    # Amortized data remains a separate cost view.
    focus_combined = pd.concat(
        [focus_aws, focus_azure],
        ignore_index=True
    )

    # Step 7: Display AWS normalization results.
    print("\nAWS FOCUS NORMALIZATION")
    print("=======================")

    print("Rows:", len(focus_aws))
    print("Columns:", len(focus_aws.columns))
    print("\nNull values:")
    print(focus_aws.isnull().sum())

    # Step 8: Display Azure Actual normalization results.
    print("\nAZURE ACTUAL FOCUS NORMALIZATION")
    print("================================")

    print("Rows:", len(focus_azure))
    print("Columns:", len(focus_azure.columns))
    print("\nSample records:")
    print(focus_azure.head())
    print("\nNull values:")
    print(focus_azure.isnull().sum())

    # Step 9: Display Azure Amortized normalization results.
    print("\nAZURE AMORTIZED FOCUS NORMALIZATION")
    print("===================================")

    print("Rows:", len(focus_azure_amortized))
    print("Columns:", len(focus_azure_amortized.columns))
    print("\nSample records:")
    print(focus_azure_amortized.head())
    print("\nNull values:")
    print(focus_azure_amortized.isnull().sum())

    # Step 10: Display combined dataset information.
    print("\nCOMBINED FOCUS DATA")
    print("===================")

    print("Total rows:", len(focus_combined))
    print("Total columns:", len(focus_combined.columns))
    print("\nProvider distribution:")
    print(focus_combined["Provider"].value_counts())

    # Step 11: Validate combined dataset.
    print("\nCOMBINED DATA VALIDATION")
    print("========================")

    print("\nMissing values:")
    print(focus_combined.isnull().sum())

    # Step 12: Analyze identical normalized rows.
    print("\nDUPLICATE ANALYSIS BY PROVIDER")
    print("==============================")

    for provider in focus_combined["Provider"].unique():

        provider_data = focus_combined[
            focus_combined["Provider"] == provider
        ]

        print(f"\nProvider: {provider}")
        print("Total records:", len(provider_data))
        print(
            "Identical normalized rows:",
            provider_data.duplicated().sum()
        )

    # Step 13: Calculate total billed cost by provider.
    print("\nTOTAL BILLED COST BY PROVIDER")
    print("=============================")

    print(
        focus_combined.groupby("Provider")["BilledCost"].sum()
    )
