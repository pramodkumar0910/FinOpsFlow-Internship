
import pandas as pd
from pathlib import Path

# Define Parquet file paths
AWS_PATH = Path("data/processed/aws_cur_sample.parquet")
AZURE_PATH = Path("data/processed/azure_cost_actual.parquet")


def inspect_aws_columns():
    print("\nAWS DATASET COLUMNS")
    print("-------------------")

    df = pd.read_parquet(AWS_PATH)

    for column in df.columns:
        print(column)


def inspect_azure_columns():
    print("\nAZURE DATASET COLUMNS")
    print("---------------------")

    df = pd.read_parquet(AZURE_PATH)

    for column in df.columns:
        print(column)

def inspect_aws_sample():
    print("\nAWS SAMPLE RECORDS")
    print("------------------")

    df = pd.read_parquet(AWS_PATH)

    print(df.head(5).to_string())


def inspect_azure_sample():
    print("\nAZURE SAMPLE RECORDS")
    print("--------------------")

    df = pd.read_parquet(AZURE_PATH)

    columns = [
        "Date",
        "ProductName",
        "MeterCategory",
        "CostInBillingCurrency",
        "BillingCurrencyCode",
        "ChargeType",
        "PricingModel",
        "ResourceId",
        "ResourceLocation"
    ]

    print(df[columns].head(5).to_string())


def inspect_billing_details():
    print("\nAWS BILLING DETAILS")
    print("-------------------")

    aws = pd.read_parquet(AWS_PATH)

    print("\nAWS LineItemType:")
    print(aws["lineItem/LineItemType"].value_counts(dropna=False))

    print("\nAWS Currency:")
    print(aws["lineItem/CurrencyCode"].value_counts(dropna=False))

    print("\nAWS Cost Summary:")
    print(aws["lineItem/UnblendedCost"].describe())

    print("\nAZURE BILLING DETAILS")
    print("---------------------")

    azure = pd.read_parquet(AZURE_PATH)

    print("\nAzure ChargeType:")
    print(azure["ChargeType"].value_counts(dropna=False))

    print("\nAzure PricingModel:")
    print(azure["PricingModel"].value_counts(dropna=False))

    print("\nAzure Currency:")
    print(azure["BillingCurrencyCode"].value_counts(dropna=False))

    print("\nAzure CostInBillingCurrency:")
    print(azure["CostInBillingCurrency"].describe())

    print("\nAzure EffectivePrice:")
    print(azure["EffectivePrice"].describe())

    print("\nAzure UnitPrice:")
    print(azure["UnitPrice"].describe())

def inspect_azure_cost_categories():
    print("\nAZURE CHARGE TYPE DETAILS")
    print("-------------------------")

    azure = pd.read_parquet(AZURE_PATH)

    print("\nRecords grouped by ChargeType:")
    print(
        azure.groupby("ChargeType", dropna=False)
        ["CostInBillingCurrency"]
        .agg(["count", "sum"])
    )

    print("\nPurchase record:")
    purchase = azure[azure["ChargeType"] == "Purchase"]

    print(
        purchase[
            [
                "Date",
                "ProductName",
                "MeterCategory",
                "CostInBillingCurrency",
                "ChargeType",
                "PricingModel",
                "BillingCurrencyCode"
            ]
        ].to_string(index=False)
    )

    print("\nNegative cost records by ChargeType:")
    negative = azure[azure["CostInBillingCurrency"] < 0]

    print(
        negative.groupby("ChargeType")
        ["CostInBillingCurrency"]
        .agg(["count", "sum"])
    )


def inspect_additional_mapping_fields():

    aws = pd.read_parquet(AWS_PATH)
    azure = pd.read_parquet(AZURE_PATH)

    print("\nAWS ADDITIONAL FIELDS")
    print("=====================")

    print("\nAWS Usage End Date:")
    print(aws["lineItem/UsageEndDate"].head(10).to_string(index=False))

    print("\nAWS Usage Account IDs:")
    print(aws["lineItem/UsageAccountId"].value_counts().to_string())

    print("\nAWS Product Codes:")
    print(aws["lineItem/ProductCode"].value_counts().to_string())

    print("\nAZURE ADDITIONAL FIELDS")
    print("=======================")

    columns = [
        "BillingAccountId",
        "BillingAccountName",
        "InvoiceSectionName",
        "PublisherName",
        "ConsumedService",
        "ServiceFamily",
        "Date",
        "Quantity",
        "EffectivePrice",
        "PayGPrice",
        "UnitPrice",
        "PricingModel"
    ]

    for column in columns:
        print(f"\n{column}:")
        print(azure[column].value_counts(dropna=False).head(10).to_string())



def inspect_commitment_pricing():

    azure = pd.read_parquet(AZURE_PATH)

    print("\nAZURE COMMITMENT PRICING DETAILS")
    print("================================")

    columns = [
        "PricingModel",
        "ChargeType",
        "Quantity",
        "EffectivePrice",
        "UnitPrice",
        "PayGPrice",
        "CostInBillingCurrency",
        "ReservationId",
        "ReservationName",
        "benefitId",
        "benefitName"
    ]

    for model in ["Reservation", "SavingsPlan"]:

        print(f"\n{model} RECORDS")
        print("----------------")

        subset = azure[azure["PricingModel"] == model]

        print("Total records:", len(subset))

        print(
            subset[columns]
            .head(10)
            .to_string(index=False)
        )

        print("\nCost summary:")
        print(subset["CostInBillingCurrency"].describe())

        print("\nMissing values:")
        print(subset[columns].isna().sum().to_string())



def inspect_missing_focus_fields():
    azure = pd.read_csv(
        "data/raw/azure/EA-Cost-Actual.csv",
        low_memory=False
    )

    columns_to_inspect = [
        "BillingAccountName",
        "InvoiceSectionName",
        "AdditionalInfo",
        "Quantity",
        "UnitOfMeasure",
        "EffectivePrice",
        "UnitPrice",
        "PayGPrice",
        "CostInBillingCurrency",
        "ProductName",
        "MeterName",
        "MeterCategory",
        "ChargeType",
        "PricingModel"
    ]

    print("\nAZURE SOURCE FIELD INSPECTION")
    print("=============================")

    for column in columns_to_inspect:
        print(f"\n{column}")

        if column in azure.columns:
            print("Non-null values:", azure[column].notna().sum())
            print("Sample values:")
            print(azure[column].dropna().unique()[:5])
        else:
            print("Column not found")

def main():
    inspect_aws_columns()
    inspect_azure_columns()
    inspect_aws_sample()
    inspect_azure_sample()
    inspect_billing_details()
    inspect_azure_cost_categories()
    inspect_additional_mapping_fields()
    inspect_commitment_pricing()
    inspect_missing_focus_fields()


if __name__ == "__main__":
    main()
