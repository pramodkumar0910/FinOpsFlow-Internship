
import pandas as pd

FILE_PATH = "data/raw/azure/EA-Cost-Actual.csv"

azure = pd.read_csv(FILE_PATH, low_memory=False)

print("AZURE PRICING FIELD VALIDATION")
print("==============================")

# Check missing values
columns = [
    "Quantity",
    "UnitOfMeasure",
    "EffectivePrice",
    "CostInBillingCurrency"
]

print("\nMissing values:")
print(azure[columns].isna().sum())

# Calculate estimated cost
azure["CalculatedCost"] = (
    azure["Quantity"] * azure["EffectivePrice"]
)

# Compare calculated cost with actual cost
azure["CostDifference"] = (
    azure["CalculatedCost"] -
    azure["CostInBillingCurrency"]
).abs()

print("\nCOST COMPARISON")
print("---------------")

print("Exact matches:",
      (azure["CostDifference"] < 0.000001).sum())

print("Non-matching records:",
      (azure["CostDifference"] >= 0.000001).sum())

print("\nSample non-matching records:")

print(
    azure.loc[
        azure["CostDifference"] >= 0.000001,
        [
            "Quantity",
            "UnitOfMeasure",
            "EffectivePrice",
            "CalculatedCost",
            "CostInBillingCurrency",
            "CostDifference"
        ]
    ].head(10).to_string(index=False)
)

print("\nUNIT OF MEASURE DISTRIBUTION")
print("----------------------------")

print(azure["UnitOfMeasure"].value_counts(dropna=False).head(15))
