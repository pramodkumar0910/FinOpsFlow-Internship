import pandas as pd

aws = pd.read_parquet(
    "data/processed/aws_cur_sample.parquet"
)

normalized = pd.read_parquet(
    "data/processed/aws_focus_normalized.parquet"
)

print("AWS PRICING QUANTITY VALIDATION")
print("===============================")

print("Original records:", len(aws))
print("Normalized records:", len(normalized))

matches = aws["lineItem/UsageAmount"].equals(
    normalized["PricingQuantity"]
)

print("PricingQuantity matches source:", matches)

print("Original total quantity:",
      aws["lineItem/UsageAmount"].sum())

print("Normalized total quantity:",
      normalized["PricingQuantity"].sum())