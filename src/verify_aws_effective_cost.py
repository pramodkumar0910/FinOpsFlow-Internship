import pandas as pd

aws = pd.read_parquet(
    "data/processed/aws_cur_sample.parquet"
)

normalized = pd.read_parquet(
    "data/processed/aws_focus_normalized.parquet"
)

print("AWS EFFECTIVE COST VALIDATION")
print("=============================")

print("\nLine item types:")
print(aws["lineItem/LineItemType"].value_counts(dropna=False))

print("\nUnblended cost total:")
print(aws["lineItem/UnblendedCost"].sum())

print("\nNormalized EffectiveCost total:")
print(normalized["EffectiveCost"].sum())

print("\nValues match:")
print(
    aws["lineItem/UnblendedCost"].equals(
        normalized["EffectiveCost"]
    )
)