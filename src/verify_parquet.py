import pandas as pd
from pathlib import Path
# AWS file paths
AWS_CSV_PATH = Path("data/raw/aws/aws_cur_sample.csv")
AWS_PARQUET_PATH = Path("data/processed/aws_cur_sample.parquet")


# Azure file paths
AZURE_CSV_PATH = Path("data/raw/azure/EA-Cost-Actual.csv")
AZURE_PARQUET_PATH = Path("data/processed/azure_cost_actual.parquet")

def verify_aws_parquet():
    """
    Verify the AWS CSV and Parquet files.
    """

    print("\nAWS PARQUET VERIFICATION")
    print("-------------------------")

    # Read original CSV
    csv_df = pd.read_csv(AWS_CSV_PATH)

    # Read converted Parquet
    parquet_df = pd.read_parquet(AWS_PARQUET_PATH)

    # Compare row counts
    print("CSV records:", len(csv_df))
    print("Parquet records:", len(parquet_df))

    # Compare column counts
    print("CSV columns:", len(csv_df.columns))
    print("Parquet columns:", len(parquet_df.columns))


def verify_azure_parquet():
    """
    Verify the Azure CSV and Parquet files.
    """

    print("\nAZURE PARQUET VERIFICATION")
    print("-------------------------")

    # Read original CSV
    csv_df = pd.read_csv(AZURE_CSV_PATH, low_memory=False)

    # Read converted Parquet
    parquet_df = pd.read_parquet(AZURE_PARQUET_PATH)

    # Compare row counts
    print("CSV records:", len(csv_df))
    print("Parquet records:", len(parquet_df))

    # Compare column counts
    print("CSV columns:", len(csv_df.columns))
    print("Parquet columns:", len(parquet_df.columns))

def verify_missing_values():
    """
    Compare missing values in CSV and Parquet files.
    """

    print("\nMISSING VALUE VERIFICATION")
    print("-------------------------")

    # Load AWS datasets
    aws_csv = pd.read_csv(AWS_CSV_PATH)
    aws_parquet = pd.read_parquet(AWS_PARQUET_PATH)

    print("\nAWS CSV missing values:", aws_csv.isnull().sum().sum())
    print("AWS Parquet missing values:", aws_parquet.isnull().sum().sum())

    # Load Azure datasets
    azure_csv = pd.read_csv(AZURE_CSV_PATH, low_memory=False)
    azure_parquet = pd.read_parquet(AZURE_PARQUET_PATH)

    print("\nAzure CSV missing values:", azure_csv.isnull().sum().sum())
    print("Azure Parquet missing values:", azure_parquet.isnull().sum().sum())

def verify_billing_costs():
    """
    Compare billing costs in CSV and Parquet files.
    """

    print("\nBILLING COST VERIFICATION")
    print("-------------------------")

    # Load AWS datasets
    aws_csv = pd.read_csv(AWS_CSV_PATH)
    aws_parquet = pd.read_parquet(AWS_PARQUET_PATH)

    # Compare AWS costs
    aws_csv_cost = aws_csv["lineItem/UnblendedCost"]
    aws_parquet_cost = aws_parquet["lineItem/UnblendedCost"]

    print("\nAWS CSV total cost:", round(aws_csv_cost.sum(), 2))
    print("AWS Parquet total cost:", round(aws_parquet_cost.sum(), 2))

    print("AWS CSV negative costs:", (aws_csv_cost < 0).sum())
    print("AWS Parquet negative costs:", (aws_parquet_cost < 0).sum())

    print("AWS CSV zero costs:", (aws_csv_cost == 0).sum())
    print("AWS Parquet zero costs:", (aws_parquet_cost == 0).sum())

    # Load Azure datasets
    azure_csv = pd.read_csv(AZURE_CSV_PATH, low_memory=False)
    azure_parquet = pd.read_parquet(AZURE_PARQUET_PATH)

    # Compare Azure costs
    azure_csv_cost = azure_csv["CostInBillingCurrency"]
    azure_parquet_cost = azure_parquet["CostInBillingCurrency"]

    print("\nAzure CSV total cost:", round(azure_csv_cost.sum(), 2))
    print("Azure Parquet total cost:", round(azure_parquet_cost.sum(), 2))

    print("Azure CSV negative costs:", (azure_csv_cost < 0).sum())
    print("Azure Parquet negative costs:", (azure_parquet_cost < 0).sum())

    print("Azure CSV zero costs:", (azure_csv_cost == 0).sum())
    print("Azure Parquet zero costs:", (azure_parquet_cost == 0).sum())

def verify_data_values():
    """
    Compare individual values between CSV and Parquet files.
    """

    print("\nDATA VALUE VERIFICATION")
    print("-------------------------")

    # Load AWS datasets
    aws_csv = pd.read_csv(AWS_CSV_PATH)
    aws_parquet = pd.read_parquet(AWS_PARQUET_PATH)

    # Convert AWS date column to datetime
    aws_csv["lineItem/UsageStartDate"] = pd.to_datetime(
        aws_csv["lineItem/UsageStartDate"]
    )

    # Compare AWS data
    try:
        pd.testing.assert_frame_equal(
            aws_csv,
            aws_parquet,
            check_dtype=False,
            check_exact=False
        )
        print("AWS: All individual values match!")

    except AssertionError as error:
        print("AWS: Data mismatch detected!")
        print(error)

    # Load Azure datasets
    azure_csv = pd.read_csv(AZURE_CSV_PATH, low_memory=False)
    azure_parquet = pd.read_parquet(AZURE_PARQUET_PATH)

    # Convert Azure date column to datetime
    azure_csv["Date"] = pd.to_datetime(
        azure_csv["Date"],
        format="%m/%d/%Y"
    )

    # Compare Azure data
    try:
        pd.testing.assert_frame_equal(
            azure_csv,
            azure_parquet,
            check_dtype=False,
            check_exact=False
        )
        print("Azure: All individual values match!")

    except AssertionError as error:
        print("Azure: Data mismatch detected!")
        print(error)


def main():
    """
    Execute AWS and Azure Parquet verification.
    """

    print("FINOPSFLOW - PARQUET VERIFICATION")

    verify_aws_parquet()

    verify_azure_parquet()

    verify_missing_values()

    verify_billing_costs()

    verify_data_values()
if __name__ == "__main__":
    main()