
import pandas as pd

sources = {
    "AWS": "data/raw/aws/aws_cur_sample.csv",
    "Azure Actual": "data/raw/azure/EA-Cost-Actual.csv",
    "Azure Amortized": "data/raw/azure/EA-Cost-Amortized.csv"
}

fields = [
    "BillingAccountName",
    "ChargeClass",
    "ChargeDescription",
    "ContractedCost",
    "ContractedUnitPrice",
    "ListCost",
    "ListUnitPrice",
    "InvoiceIssuerName"
]

for name, path in sources.items():
    df = pd.read_csv(path, low_memory=False)

    print(f"\n{name}")
    print("=" * 60)

    for field in fields:
        if field in df.columns:
            print(
                f"{field}: PRESENT | "
                f"Non-null: {df[field].notna().sum()} | "
                f"Total: {len(df)}"
            )
        else:
            print(f"{field}: NOT AVAILABLE")
