
import pandas as pd
from pathlib import Path


# Define the AWS CUR dataset location
DATASET_PATH = Path("data/raw/aws/aws_cur_sample.csv")


def load_dataset():
    """
    Load the synthetic AWS CUR dataset.
    """

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH)

    print("AWS CUR dataset loaded successfully!")

    return df


def check_missing_values(df):
    """
    Check for missing values in the dataset.
    """

    print("\nMISSING VALUE CHECK")
    print("-------------------------")

    missing_values = df.isnull().sum().sum()

    print("Total missing values:", missing_values)


def check_duplicate_records(df):
    """
    Check for duplicate billing records.
    """

    print("\nDUPLICATE RECORD CHECK")
    print("-------------------------")

    duplicate_ids = df["identity/LineItemId"].duplicated().sum()

    duplicate_rows = df.duplicated().sum()

    print("Duplicate LineItem IDs:", duplicate_ids)
    print("Duplicate rows:", duplicate_rows)


def check_billing_dates(df):
    """
    Check whether billing usage dates are valid.
    """

    print("\nBILLING DATE CHECK")
    print("-------------------------")

    usage_dates = pd.to_datetime(
        df["lineItem/UsageStartDate"],
        errors="coerce"
    )

    invalid_dates = usage_dates.isna().sum()

    print("Invalid usage dates:", invalid_dates)


def check_billing_costs(df):
    """
    Check billing cost values.
    """

    print("\nBILLING COST CHECK")
    print("-------------------------")

    costs = df["lineItem/UnblendedCost"]

    print("Negative costs:", (costs < 0).sum())
    print("Zero costs:", (costs == 0).sum())
    print("Total AWS cost:", round(costs.sum(), 2))

def check_billing_currency(df):
    """
    Check the currencies used in AWS billing records.
    """

    print("\nBILLING CURRENCY CHECK")
    print("-------------------------")

    currencies = df["lineItem/CurrencyCode"].value_counts()

    print(currencies)

def check_data_types(df):
    """
    Check data types of important AWS billing columns.
    """

    print("\nDATA TYPE CHECK")
    print("-------------------------")

    columns = [
        "lineItem/UsageStartDate",
        "lineItem/UsageAmount",
        "lineItem/UnblendedCost",
        "lineItem/CurrencyCode"
    ]

    print(df[columns].dtypes)

def inspect_date_formats(df):
    """
    Display sample AWS usage dates.
    """

    print("\nDATE FORMAT INSPECTION")
    print("-------------------------")

    print(df["lineItem/UsageStartDate"].head(5))


def main():
    """
    Execute all AWS CUR data quality checks.
    """

    df = load_dataset()

    check_missing_values(df)
    check_duplicate_records(df)
    check_billing_dates(df)
    check_billing_costs(df)
    check_billing_currency(df)
    check_data_types(df)
    inspect_date_formats(df)

if __name__ == "__main__":
    main()
