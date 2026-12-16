import pandas as pd
from pathlib import Path
DATASET_PATH = Path("data/raw/azure/EA-Cost-Actual.csv")
def load_dataset():
    """
    Load the Azure billing dataset.
    """

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Azure dataset not found at: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH, low_memory=False)

    print("Azure billing dataset loaded successfully!")

    return df

def check_missing_values(df):
    """
    Check for missing values in the Azure dataset.
    """

    print("\nMISSING VALUE CHECK")
    print("-------------------------")

    missing_values = df.isnull().sum()

    print("Missing values in each column:")
    print(missing_values)

    total_missing = missing_values.sum()

    print("\nTotal missing values:", total_missing)

def check_duplicate_records(df):
    """
    Check for duplicate billing records.
    """

    print("\nDUPLICATE RECORD CHECK")
    print("-------------------------")

    duplicate_rows = df.duplicated().sum()

    print("Duplicate rows:", duplicate_rows)

def check_billing_dates(df):
    """
    Check whether Azure billing dates are valid.
    """

    print("\nBILLING DATE CHECK")
    print("-------------------------")

    billing_dates = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    invalid_dates = billing_dates.isna().sum()

    print("Invalid billing dates:", invalid_dates)

    print("Earliest billing date:", billing_dates.min())
    print("Latest billing date:", billing_dates.max())

def check_billing_costs(df):
    """
    Check Azure billing cost values.
    """

    print("\nBILLING COST CHECK")
    print("-------------------------")

    costs = pd.to_numeric(
        df["CostInBillingCurrency"],
        errors="coerce"
    )

    print("Missing or invalid cost values:", costs.isna().sum())
    print("Negative costs:", (costs < 0).sum())
    print("Zero costs:", (costs == 0).sum())
    print("Total Azure billing cost:", round(costs.sum(), 2))
def check_billing_currency(df):
    """
    Check the currencies used in Azure billing records.
    """

    print("\nBILLING CURRENCY CHECK")
    print("-------------------------")

    currencies = df["BillingCurrencyCode"].value_counts()

    print(currencies)

def check_data_types(df):
    """
    Check data types of important Azure billing columns.
    """

    print("\nDATA TYPE CHECK")
    print("-------------------------")

    columns = [
        "Date",
        "Quantity",
        "EffectivePrice",
        "CostInBillingCurrency",
        "BillingCurrencyCode"
    ]

    print(df[columns].dtypes)

def inspect_date_formats(df):
    """
    Display sample Azure billing dates.
    """

    print("\nDATE FORMAT INSPECTION")
    print("-------------------------")

    print(df["Date"].head(5))


def main():
    """
    Execute all Azure billing data-quality checks.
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