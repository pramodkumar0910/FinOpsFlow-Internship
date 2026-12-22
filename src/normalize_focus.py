
import pandas as pd
from pathlib import Path

from focus_mapping import (
    CHARGE_CATEGORY_MAPPING,
    SERVICE_CATEGORY_MAPPING
)


# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

AWS_FILE = "data/processed/aws_cur_sample.parquet"
AZURE_FILE = "data/processed/azure_cost_actual.parquet"

AZURE_AMORTIZED_FILE = "data/raw/azure/EA-Cost-Amortized.csv"

AZURE_FOCUS_REFERENCE_FILE = "data/raw/azure/EA-Cost-FOCUS_1.0.csv"


# --------------------------------------------------
# STEP 1: LOAD BILLING DATA
# --------------------------------------------------

def load_billing_data():
    """Load AWS, Azure billing, and FOCUS reference data."""

    aws = pd.read_parquet(AWS_FILE)

    azure = pd.read_parquet(AZURE_FILE)

    amortized = pd.read_csv(
        AZURE_AMORTIZED_FILE,
        low_memory=False
    )

    focus_reference = pd.read_csv(
        AZURE_FOCUS_REFERENCE_FILE,
        low_memory=False
    )

    print("AWS records loaded:", len(aws))
    print("Azure Actual records loaded:", len(azure))
    print("Azure Amortized records loaded:", len(amortized))
    print("Azure FOCUS reference records loaded:", len(focus_reference))

    return aws, azure, amortized, focus_reference


# --------------------------------------------------
# STEP 2: BUILD AZURE SERVICE CATEGORY LOOKUP
# --------------------------------------------------

def build_azure_service_category_mapping(focus_reference):
    """
    Build a ResourceId-to-ServiceCategory lookup
    using the Azure FOCUS reference dataset.
    """

    reference = focus_reference[
        ["ResourceId", "ServiceCategory"]
    ].copy()

    # Normalize ResourceIds to lowercase.
    reference["ResourceIdKey"] = (
        reference["ResourceId"].str.lower()
    )

    # Remove records without ResourceId or ServiceCategory.
    reference = reference.dropna(
        subset=["ResourceIdKey", "ServiceCategory"]
    )

    # Check for conflicting categories.
    category_counts = (
        reference.groupby("ResourceIdKey")["ServiceCategory"]
        .nunique()
    )

    conflicts = category_counts[category_counts > 1]

    if not conflicts.empty:
        raise ValueError(
            "Conflicting ServiceCategories found:\n"
            f"{conflicts}"
        )

    # Remove duplicate ResourceId entries.
    reference = reference.drop_duplicates(
        subset=["ResourceIdKey"]
    )

    # Create lookup.
    mapping = reference.set_index(
        "ResourceIdKey"
    )["ServiceCategory"]

    print("\nAZURE SERVICE CATEGORY MAPPING")
    print("==============================")
    print("Unique ResourceIds:", len(mapping))
    print("Conflicting ResourceIds:", len(conflicts))

    return mapping


# --------------------------------------------------
# STEP 3: NORMALIZE AWS BILLING DATA
# --------------------------------------------------

def normalize_aws(aws):
    """Convert AWS billing columns into common FOCUS-style columns."""

    focus_aws = pd.DataFrame(index=aws.index)

    focus_aws["Provider"] = "AWS"
    focus_aws["Publisher"] = None

    focus_aws["BillingAccountId"] = (
        aws["lineItem/UsageAccountId"]
    )

    focus_aws["BilledCost"] = (
        aws["lineItem/UnblendedCost"]
    )

    # Provisional mapping for synthetic Usage-only data.
    focus_aws["EffectiveCost"] = (
        aws["lineItem/UnblendedCost"]
    )

    focus_aws["BillingCurrency"] = (
        aws["lineItem/CurrencyCode"]
    )

    focus_aws["BillingPeriodStart"] = pd.to_datetime(
        aws["bill/BillingPeriodStartDate"],
        utc=True
    )

    focus_aws["BillingPeriodEnd"] = pd.to_datetime(
        aws["bill/BillingPeriodEndDate"],
        utc=True
    )

    focus_aws["ChargePeriodStart"] = pd.to_datetime(
        aws["lineItem/UsageStartDate"],
        utc=True
    )

    focus_aws["ChargePeriodEnd"] = pd.to_datetime(
        aws["lineItem/UsageEndDate"],
        utc=True
    )

    focus_aws["ServiceName"] = (
        aws["product/ProductName"]
    )

    focus_aws["ChargeDescription"] = (
        aws["lineItem/UsageType"]
    )

    focus_aws["ServiceCategory"] = (
        aws["lineItem/ProductCode"].map(
            SERVICE_CATEGORY_MAPPING["aws"]
        )
    )

    focus_aws["ChargeCategory"] = (
        aws["lineItem/LineItemType"].map(
            CHARGE_CATEGORY_MAPPING["aws"]
        )
    )

    focus_aws["PricingQuantity"] = (
        aws["lineItem/UsageAmount"]
    )

    focus_aws["PricingUnit"] = None

    focus_aws["RegionId"] = aws["product/region"]

    focus_aws["ResourceId"] = None
    focus_aws["ResourceName"] = None

    focus_aws["ChargeClass"] = pd.Series(
        pd.NA,
        index=focus_aws.index,
        dtype="string"
    )

    return focus_aws


# --------------------------------------------------
# STEP 4: NORMALIZE AZURE ACTUAL BILLING DATA
# --------------------------------------------------

def normalize_azure(azure, service_category_mapping):
    """Normalize Azure Actual Cost data."""

    focus_azure = pd.DataFrame(index=azure.index)

    focus_azure["Provider"] = "Microsoft"

    focus_azure["Publisher"] = (
        azure["PublisherName"]
    )

    focus_azure["BillingAccountId"] = (
        azure["BillingAccountId"].astype("string")
    )

    focus_azure["BillingAccountName"] = (
        azure["BillingAccountName"]
    )

    focus_azure["BilledCost"] = (
        azure["CostInBillingCurrency"]
    )

    focus_azure["BillingCurrency"] = (
        azure["BillingCurrencyCode"]
    )

    focus_azure["BillingPeriodStart"] = pd.to_datetime(
        azure["BillingPeriodStartDate"],
        format="%m/%d/%Y",
        utc=True
    )

    focus_azure["BillingPeriodEnd"] = (
        pd.to_datetime(
            azure["BillingPeriodEndDate"],
            format="%m/%d/%Y",
            utc=True
        ) + pd.Timedelta(days=1)
    )

    focus_azure["ChargePeriodStart"] = pd.to_datetime(
        azure["Date"],
        format="%m/%d/%Y",
        utc=True
    )

    focus_azure["ChargePeriodEnd"] = (
        focus_azure["ChargePeriodStart"]
        + pd.Timedelta(days=1)
    )

    focus_azure["ServiceName"] = (
        azure["ProductName"]
    )

    focus_azure["ChargeDescription"] = (
        azure["ProductName"]
    )

    # Classify using the FOCUS ResourceId reference.
    resource_id_keys = azure["ResourceId"].str.lower()

    focus_azure["ServiceCategory"] = (
        resource_id_keys.map(service_category_mapping)
    )

    focus_azure["ChargeCategory"] = (
        azure["ChargeType"].map(
            CHARGE_CATEGORY_MAPPING["azure"]
        )
    )

    focus_azure["PricingQuantity"] = (
        azure["Quantity"]
    )

    focus_azure["PricingUnit"] = (
        azure["UnitOfMeasure"]
    )

    focus_azure["RegionId"] = (
        azure["ResourceLocation"]
    )

    focus_azure["ResourceId"] = (
        azure["ResourceId"]
    )

    focus_azure["ResourceName"] = (
        azure["ResourceName"]
    )

    focus_azure["ConsumedQuantity"] = (
        azure["Quantity"]
    )

    focus_azure["ConsumedUnit"] = (
        azure["UnitOfMeasure"]
    )

    focus_azure["SubAccountId"] = (
        "/subscriptions/" + azure["SubscriptionId"].astype("string")
    ).where(azure["SubscriptionId"].notna(), None)

    focus_azure["SubAccountName"] = (
        azure["SubscriptionName"]
    )

    focus_azure["x_ResourceGroupName"] = (
        azure["ResourceGroup"]
    )

    focus_azure["x_SkuMeterId"] = (
        azure["MeterId"]
    )

    focus_azure["x_SkuMeterName"] = (
        azure["MeterName"]
    )

    focus_azure["x_SkuMeterSubcategory"] = (
        azure["MeterSubCategory"]
    )

    focus_azure["ChargeClass"] = pd.Series(
        pd.NA,
        index=focus_azure.index,
        dtype="string"
    )

    return focus_azure


# --------------------------------------------------
# STEP 5: NORMALIZE AZURE AMORTIZED BILLING DATA
# --------------------------------------------------

def normalize_azure_amortized(amortized, service_category_mapping):
    """Normalize Azure Amortized Cost data."""

    focus_azure_amortized = pd.DataFrame(index=amortized.index)

    focus_azure_amortized["Provider"] = "Microsoft"

    focus_azure_amortized["Publisher"] = (
        amortized["PublisherName"]
    )

    focus_azure_amortized["BillingAccountId"] = (
        amortized["BillingAccountId"].astype("string")
    )

    focus_azure_amortized["BillingAccountName"] = (
        amortized["BillingAccountName"]
    )

    focus_azure_amortized["EffectiveCost"] = (
        amortized["CostInBillingCurrency"]
    )

    # No reliable record-level BilledCost mapping established.
    focus_azure_amortized["BilledCost"] = pd.Series(
        pd.NA,
        index=focus_azure_amortized.index,
        dtype="Float64"
    )

    focus_azure_amortized["BillingCurrency"] = (
        amortized["BillingCurrencyCode"]
    )

    focus_azure_amortized["BillingPeriodStart"] = pd.to_datetime(
        amortized["BillingPeriodStartDate"],
        format="%m/%d/%Y",
        utc=True
    )

    focus_azure_amortized["BillingPeriodEnd"] = (
        pd.to_datetime(
            amortized["BillingPeriodEndDate"],
            format="%m/%d/%Y",
            utc=True
        ) + pd.Timedelta(days=1)
    )

    focus_azure_amortized["ChargePeriodStart"] = pd.to_datetime(
        amortized["Date"],
        format="%m/%d/%Y",
        utc=True
    )

    focus_azure_amortized["ChargePeriodEnd"] = (
        focus_azure_amortized["ChargePeriodStart"]
        + pd.Timedelta(days=1)
    )

    focus_azure_amortized["ServiceName"] = (
        amortized["ProductName"]
    )

    focus_azure_amortized["ChargeDescription"] = (
        amortized["ProductName"]
    )

    # First classify using the FOCUS ResourceId reference.
    resource_id_keys = amortized["ResourceId"].str.lower()

    focus_azure_amortized["ServiceCategory"] = (
        resource_id_keys.map(service_category_mapping)
    )

    # Fallback for unmapped Virtual Machine resources.
    # Both source metadata fields must support Compute.
    unmapped_vm_compute = (
        focus_azure_amortized["ServiceCategory"].isna()
        & amortized["MeterCategory"].eq("Virtual Machines")
        & amortized["ServiceFamily"].eq("Compute")
    )

    focus_azure_amortized.loc[
        unmapped_vm_compute, "ServiceCategory"
    ] = "Compute"

    # Identify unused Savings Plan records.
    unused_savings_plan = (
        (amortized["ChargeType"] == "UnusedSavingsPlan")
        & (amortized["PricingModel"] == "SavingsPlan")
    )

    # Normalize unused Savings Plan records.
    focus_azure_amortized.loc[
        unused_savings_plan, "ServiceName"
    ] = "Azure Savings Plan for Compute"

    focus_azure_amortized.loc[
        unused_savings_plan, "ServiceCategory"
    ] = "Compute"

    focus_azure_amortized.loc[
        unused_savings_plan, "ChargeDescription"
    ] = pd.NA

    # Map ChargeCategory.
    focus_azure_amortized["ChargeCategory"] = (
        amortized["ChargeType"].map(
            CHARGE_CATEGORY_MAPPING["azure"]
        )
    )

    focus_azure_amortized["PricingQuantity"] = (
        amortized["Quantity"]
    )

    focus_azure_amortized["PricingUnit"] = (
        amortized["UnitOfMeasure"]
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

    # Preserve additional Azure billing details.
    focus_azure_amortized["ConsumedQuantity"] = (
        amortized["Quantity"]
    )

    focus_azure_amortized["ConsumedUnit"] = (
        amortized["UnitOfMeasure"]
    )

    focus_azure_amortized["SubAccountId"] = (
        "/subscriptions/" + amortized["SubscriptionId"].astype(str)
    ).where(amortized["SubscriptionId"].notna(), None)

    focus_azure_amortized["SubAccountName"] = (
        amortized["SubscriptionName"]
    )

    focus_azure_amortized["x_ResourceGroupName"] = (
        amortized["ResourceGroup"]
    )

    focus_azure_amortized["x_SkuMeterId"] = (
        amortized["MeterId"]
    )

    focus_azure_amortized["x_SkuMeterName"] = (
        amortized["MeterName"]
    )

    focus_azure_amortized["x_SkuMeterSubcategory"] = (
        amortized["MeterSubCategory"]
    )

    focus_azure_amortized["ChargeClass"] = pd.Series(
        pd.NA,
        index=focus_azure_amortized.index,
        dtype="string"
    )

    return focus_azure_amortized


# --------------------------------------------------
# STEP 6: MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    # Load all four datasets.
    aws, azure, amortized, focus_reference = load_billing_data()

    # Build the Azure ResourceId lookup once.
    service_category_mapping = (
        build_azure_service_category_mapping(focus_reference)
    )

    # Normalize all three billing datasets.
    focus_aws = normalize_aws(aws)

    focus_azure = normalize_azure(
        azure,
        service_category_mapping
    )

    focus_azure_amortized = normalize_azure_amortized(
        amortized,
        service_category_mapping
    )

    # --------------------------------------------------
    # STEP 7: VALIDATE SERVICE CATEGORY MAPPING
    # --------------------------------------------------

    print("\nSERVICE CATEGORY MAPPING VALIDATION")
    print("===================================")

    for name, dataset in [
        ("Azure Actual", focus_azure),
        ("Azure Amortized", focus_azure_amortized)
    ]:

        mapped = dataset["ServiceCategory"].notna().sum()
        unmapped = dataset["ServiceCategory"].isna().sum()

        print(f"\n{name}")
        print("Total records:", len(dataset))
        print("Mapped records:", mapped)
        print("Unmapped records:", unmapped)
        print(
            "Mapping coverage:",
            round(mapped / len(dataset) * 100, 2),
            "%"
        )

        print("\nCategory distribution:")
        print(
            dataset["ServiceCategory"].value_counts(
                dropna=False
            ).to_string()
        )

    # --------------------------------------------------
    # STEP 8: VERIFY UNUSED SAVINGS PLAN
    # --------------------------------------------------

    print("\nUNUSED SAVINGS PLAN NORMALIZATION CHECK")
    print("=======================================")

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
    print(
        unused_records[columns_to_check].to_string(index=False)
    )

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

    # --------------------------------------------------
    # STEP 9: INSPECT UNMAPPED CHARGE CATEGORIES
    # --------------------------------------------------

    print("\nUNMAPPED CHARGE CATEGORY VALUES")
    print("================================")

    print(
        amortized.loc[
            focus_azure_amortized["ChargeCategory"].isnull(),
            "ChargeType"
        ].value_counts(dropna=False)
    )

    # --------------------------------------------------
    # STEP 10: COMBINE AWS AND AZURE ACTUAL ONLY
    # --------------------------------------------------

    # Amortized remains a separate cost view.
    focus_combined = pd.concat(
        [focus_aws, focus_azure],
        ignore_index=True
    )

    # --------------------------------------------------
    # STEP 11: DISPLAY NORMALIZATION RESULTS
    # --------------------------------------------------

    for name, dataset in [
        ("AWS", focus_aws),
        ("AZURE ACTUAL", focus_azure),
        ("AZURE AMORTIZED", focus_azure_amortized)
    ]:

        print(f"\n{name} NORMALIZATION")
        print("=" * (len(name) + 14))

        print("Rows:", len(dataset))
        print("Columns:", len(dataset.columns))

        print("\nSample records:")
        print(dataset.head())

        print("\nNull values:")
        print(dataset.isnull().sum())

    # --------------------------------------------------
    # STEP 12: COMBINED DATA VALIDATION
    # --------------------------------------------------

    print("\nCOMBINED FOCUS DATA")
    print("===================")

    print("Total rows:", len(focus_combined))
    print("Total columns:", len(focus_combined.columns))

    print("\nProvider distribution:")
    print(focus_combined["Provider"].value_counts())

    print("\nMissing values:")
    print(focus_combined.isnull().sum())

    # --------------------------------------------------
    # STEP 13: DUPLICATE ANALYSIS
    # --------------------------------------------------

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

    # --------------------------------------------------
    # STEP 14: TOTAL BILLED COST BY PROVIDER
    # --------------------------------------------------

    print("\nTOTAL BILLED COST BY PROVIDER")
    print("=============================")

    print(
        focus_combined.groupby("Provider")["BilledCost"].sum()
    )

    # --------------------------------------------------
    # STEP 15: SAVE NORMALIZED DATASETS
    # --------------------------------------------------

    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    focus_aws.to_parquet(
        output_dir / "aws_focus_normalized.parquet",
        index=False
    )

    focus_azure.to_parquet(
        output_dir / "azure_actual_focus_normalized.parquet",
        index=False
    )

    focus_azure_amortized.to_parquet(
        output_dir / "azure_amortized_focus_normalized.parquet",
        index=False
    )

    print("\nNORMALIZED DATASETS SAVED")
    print("=========================")

    print("AWS: aws_focus_normalized.parquet")
    print("Azure Actual: azure_actual_focus_normalized.parquet")
    print("Azure Amortized: azure_amortized_focus_normalized.parquet")
