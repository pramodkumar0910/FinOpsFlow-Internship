import pandas as pd
from pathlib import Path

# Define the FOCUS dataset location
DATASET_PATH = Path("data/raw/focus/focus_sample_100000.csv")
def load_dataset():
    """
    Load the FOCUS billing dataset.
    """

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH, low_memory=False)

    print("FOCUS dataset loaded successfully!")

    return df


def analyze_providers(df):
    """
    Count billing records for each cloud provider.
    """

    print("\nCLOUD PROVIDER ANALYSIS")
    print("-------------------------")

    provider_counts = df["ProviderName"].value_counts(
        dropna=False
    )

    print(provider_counts)


def analyze_billing_costs(df):
    """
    Calculate total billed cost for each cloud provider.
    """

    print("\nBILLING COST ANALYSIS")
    print("-------------------------")

    billing_summary = df.groupby("ProviderName")["BilledCost"].sum()

    print(billing_summary)


def analyze_data_quality(df):
    """
    Identify missing and negative billing values.
    """

    print("\nDATA QUALITY ANALYSIS")
    print("-------------------------")

    missing_costs = df["BilledCost"].isna().sum()
    negative_costs = (df["BilledCost"] < 0).sum()

    print("Missing billed cost values:", missing_costs)
    print("Negative billed cost records:", negative_costs)


def analyze_service_categories(df):
    """
    Analyze billing records by service category.
    """

    print("\nSERVICE CATEGORY ANALYSIS")
    print("-------------------------")

    category_counts = df["ServiceCategory"].value_counts(
        dropna=False
    )

    print(category_counts)


def analyze_billing_dates(df):
    """
    Analyze the billing date range.
    """

    print("\nBILLING DATE ANALYSIS")
    print("-------------------------")

    df["ChargePeriodStart"] = pd.to_datetime(
        df["ChargePeriodStart"],
        errors="coerce"
    )

    df["ChargePeriodEnd"] = pd.to_datetime(
        df["ChargePeriodEnd"],
        errors="coerce"
    )

    earliest_date = df["ChargePeriodStart"].min()
    latest_date = df["ChargePeriodEnd"].max()

    print("Earliest billing date:", earliest_date)
    print("Latest billing date:", latest_date)

    
def main():
    """
    Execute the FOCUS dataset profiling process.
    """

    df = load_dataset()

    print("\nDATASET OVERVIEW")
    print("-------------------------")

    print("Total rows:", df.shape[0])
    print("Total columns:", df.shape[1])
    analyze_providers(df)
    analyze_billing_costs(df)
    analyze_data_quality(df)
    analyze_service_categories(df)
    analyze_billing_dates(df)


if __name__ == "__main__":
    main()