import pandas as pd

AWS_FILE = "data/processed/aws_cur_sample.parquet"

aws = pd.read_parquet(AWS_FILE)

print("AWS EFFECTIVE COST ANALYSIS")
print("===========================")

print("\nCharge types:")
print(aws["lineItem/LineItemType"].value_counts())

print("\nTotal UnblendedCost:")
print(aws["lineItem/UnblendedCost"].sum())

print("\nCost statistics:")
print(aws["lineItem/UnblendedCost"].describe())

print("\nNegative costs:")
print((aws["lineItem/UnblendedCost"] < 0).sum())

print("\nZero costs:")
print((aws["lineItem/UnblendedCost"] == 0).sum())

print("\nSample records:")
print(
    aws[
        [
            "lineItem/LineItemType",
            "lineItem/UnblendedCost",
            "lineItem/UnblendedRate",
            "lineItem/UsageAmount"
        ]
    ].head(10)
)