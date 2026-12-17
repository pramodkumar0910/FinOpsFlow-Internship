
import pandas as pd

# File location
FILE_PATH = "data/raw/azure/EA-Cost-Amortized.csv"

# Load the Azure amortized billing dataset
azure = pd.read_csv(FILE_PATH, low_memory=False)

print("\nAZURE AMORTIZED DATASET")
print("======================")

# Display dataset dimensions
print("Number of rows:", azure.shape[0])
print("Number of columns:", azure.shape[1])

# Display all column names
print("\nCOLUMN NAMES")
print("------------")

for column in azure.columns:
    print(column)

# Display important cost-related columns
important_columns = [
    column for column in [
        "Date",
        "ProductName",
        "ChargeType",
        "PricingModel",
        "Quantity",
        "CostInBillingCurrency",
        "EffectivePrice",
        "UnitPrice",
        "BillingCurrencyCode",
        "ResourceId",
        "ReservationId",
        "benefitId"
    ]
    if column in azure.columns
]

print("\nIMPORTANT COLUMN SAMPLES")
print("------------------------")

print(azure[important_columns].head(10).to_string(index=False))

# Display total cost
if "CostInBillingCurrency" in azure.columns:
    print("\nTOTAL AMORTIZED COST")
    print("--------------------")
    print(azure["CostInBillingCurrency"].sum())

# Display cost statistics
if "CostInBillingCurrency" in azure.columns:
    print("\nCOST SUMMARY")
    print("------------")
    print(azure["CostInBillingCurrency"].describe())
    print("\nCOST COMPARISON BY PRICING MODEL")
print("================================")

actual = pd.read_csv(
    "data/raw/azure/EA-Cost-Actual.csv",
    low_memory=False
)

amortized = pd.read_csv(
    "data/raw/azure/EA-Cost-Amortized.csv",
    low_memory=False
)

for name, dataset in [
    ("ACTUAL", actual),
    ("AMORTIZED", amortized)
]:
    print(f"\n{name} DATASET")
    print("----------------")

    summary = dataset.groupby(
        "PricingModel",
        dropna=False
    ).agg(
        record_count=("CostInBillingCurrency", "count"),
        total_cost=("CostInBillingCurrency", "sum")
    )

    print(summary.to_string())

print("\nCOST COMPARISON BY CHARGE TYPE")
print("==============================")

for name, dataset in [
    ("ACTUAL", actual),
    ("AMORTIZED", amortized)
]:
    print(f"\n{name} DATASET")

    summary = dataset.groupby(
        "ChargeType",
        dropna=False
    ).agg(
        record_count=("CostInBillingCurrency", "count"),
        total_cost=("CostInBillingCurrency", "sum")
    )

    print(summary.to_string())

print("\nRESERVATION AND SAVINGS PLAN COMPARISON")
print("=======================================")

columns = [
    "Date",
    "ProductName",
    "ChargeType",
    "PricingModel",
    "Quantity",
    "CostInBillingCurrency",
    "EffectivePrice",
    "UnitPrice",
    "PayGPrice",
    "ReservationId",
    "benefitId",
    "benefitName"
]

for name, dataset in [
    ("ACTUAL", actual),
    ("AMORTIZED", amortized)
]:
    print(f"\n{name} - RESERVATION RECORDS")
    print("--------------------------------")

    reservation = dataset[
        dataset["PricingModel"] == "Reservation"
    ]

    print("Record count:", len(reservation))

    print(
        reservation[columns]
        .head(5)
        .to_string(index=False)
    )

    print(f"\n{name} - SAVINGS PLAN RECORDS")
    print("--------------------------------")

    savings = dataset[
        dataset["PricingModel"] == "SavingsPlan"
    ]

    print("Record count:", len(savings))

    print(
        savings[columns]
        .head(5)
        .to_string(index=False)
    )

    print(f"\n{name} - UNUSED SAVINGS PLAN RECORDS")
    print("--------------------------------")

    unused = dataset[
        dataset["ChargeType"] == "UnusedSavingsPlan"
    ]

    print("Record count:", len(unused))

    if not unused.empty:
        print(
            unused[columns]
            .head(5)
            .to_string(index=False)
        )
    
print("\nUNUSED SAVINGS PLAN ANALYSIS")
print("============================")

unused = amortized[
    amortized["ChargeType"] == "UnusedSavingsPlan"
].copy()

print("Total records:", len(unused))

print("\nTotal cost:")
print(unused["CostInBillingCurrency"].sum())

print("\nCharge details:")
print(
    unused[
        [
            "Date",
            "ProductName",
            "ChargeType",
            "PricingModel",
            "Quantity",
            "CostInBillingCurrency",
            "EffectivePrice",
            "benefitId",
            "benefitName"
        ]
    ].to_string(index=False)
)

print("\nUnique ChargeType values:")
print(amortized["ChargeType"].value_counts(dropna=False))



