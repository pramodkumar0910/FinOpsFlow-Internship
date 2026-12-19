
import pandas as pd

AWS_FILE = "data/processed/aws_focus_normalized.parquet"
AZURE_ACTUAL_FILE = "data/processed/azure_actual_focus_normalized.parquet"
AZURE_AMORTIZED_FILE = "data/processed/azure_amortized_focus_normalized.parquet"

MANDATORY_COLUMNS = [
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

datasets = {
    "AWS": AWS_FILE,
    "Azure Actual": AZURE_ACTUAL_FILE,
    "Azure Amortized": AZURE_AMORTIZED_FILE
}

for name, file_path in datasets.items():

    df = pd.read_parquet(file_path)

    missing_columns = [
        column for column in MANDATORY_COLUMNS
        if column not in df.columns
    ]

    print(f"\n{name}")
    print("=" * len(name))

    print("Total columns:", len(df.columns))
    print("Mandatory columns:", len(MANDATORY_COLUMNS))
    print("Present mandatory columns:",
          len(MANDATORY_COLUMNS) - len(missing_columns))

    print("Missing mandatory columns:", missing_columns)
