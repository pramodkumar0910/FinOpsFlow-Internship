import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path
# AWS file paths
AWS_CSV_PATH = Path("data/raw/aws/aws_cur_sample.csv")
AWS_PARQUET_PATH = Path("data/processed/aws_cur_sample.parquet")


# Azure file paths
AZURE_CSV_PATH = Path("data/raw/azure/EA-Cost-Actual.csv")
AZURE_PARQUET_PATH = Path("data/processed/azure_cost_actual.parquet")

def convert_aws_to_parquet():
    """
    Convert the AWS CUR CSV file into Parquet format.
    """

    print("\nConverting AWS billing data...")

    # Read the AWS CSV file
    df = pd.read_csv(AWS_CSV_PATH)

    # Convert usage date column into datetime format
    df["lineItem/UsageStartDate"] = pd.to_datetime(
        df["lineItem/UsageStartDate"]
    )

    # Create the output directory if it doesn't exist
    AWS_PARQUET_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save the dataframe as a Parquet file
    df.to_parquet(
        AWS_PARQUET_PATH,
        engine="pyarrow",
        index=False
    )

    print("AWS Parquet file created successfully!")
    print("Total records:", len(df))
    print("Saved at:", AWS_PARQUET_PATH)


def convert_azure_to_parquet():
    """
    Convert the Azure billing CSV file into Parquet format.
    """

    print("\nConverting Azure billing data...")

    # Read the Azure CSV file
    df = pd.read_csv(AZURE_CSV_PATH, low_memory=False)

    # Convert billing date into datetime format
    df["Date"] = pd.to_datetime(
        df["Date"],
        format="%m/%d/%Y"
    )

    # Create the output directory if it doesn't exist
    AZURE_PARQUET_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save the dataframe as a Parquet file
    df.to_parquet(
        AZURE_PARQUET_PATH,
        engine="pyarrow",
        index=False
    )

    print("Azure Parquet file created successfully!")
    print("Total records:", len(df))
    print("Saved at:", AZURE_PARQUET_PATH)


def main():
    """
    Execute AWS and Azure CSV to Parquet conversions.
    """

    print("FINOPSFLOW - CSV TO PARQUET CONVERSION")

    convert_aws_to_parquet()

    convert_azure_to_parquet()

    print("\nBoth datasets converted successfully!")


if __name__ == "__main__":
    main()