
import pandas as pd

datasets = {
    "AWS": {
        "raw": "data/raw/aws/aws_cur_sample.csv",
        "normalized": "data/processed/aws_focus_normalized.parquet"
    },
    "Azure Actual": {
        "raw": "data/raw/azure/EA-Cost-Actual.csv",
        "normalized": "data/processed/azure_actual_focus_normalized.parquet"
    },
    "Azure Amortized": {
        "raw": "data/raw/azure/EA-Cost-Amortized.csv",
        "normalized": "data/processed/azure_amortized_focus_normalized.parquet"
    }
}

fields = [
    "BillingAccountName",
    "ChargeClass",
    "ChargeDescription",
    "ContractedCost",
    "ContractedUnitPrice",
    "ListCost",
    "ListUnitPrice",
    "InvoiceIssuer"
]

for name, paths in datasets.items():
    raw_df = pd.read_csv(paths["raw"], low_memory=False)
    normalized_df = pd.read_parquet(paths["normalized"])

    print(f"\n{name}")
    print("=" * 65)

    for field in fields:
        raw_status = "PRESENT" if field in raw_df.columns else "NOT IN RAW"
        normalized_status = (
            "PRESENT" if field in normalized_df.columns else "MISSING"
        )

        if field in normalized_df.columns:
            non_null = normalized_df[field].notna().sum()
            total = len(normalized_df)
            print(
                f"{field}: Raw={raw_status} | "
                f"Normalized={normalized_status} | "
                f"Non-null={non_null}/{total}"
            )
        else:
            print(
                f"{field}: Raw={raw_status} | "
                f"Normalized={normalized_status}"
            )
