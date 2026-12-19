import pandas as pd

from focus_mapping import (
    CHARGE_CATEGORY_MAPPING,
    SERVICE_CATEGORY_MAPPING
)

aws = pd.read_parquet(
    "data/processed/aws_cur_sample.parquet"
)

normalized = pd.read_parquet(
    "data/processed/aws_focus_normalized.parquet"
)

expected_service = aws["lineItem/ProductCode"].map(
    SERVICE_CATEGORY_MAPPING["aws"]
)

expected_charge = aws["lineItem/LineItemType"].map(
    CHARGE_CATEGORY_MAPPING["aws"]
)

print("AWS CATEGORY MAPPING VALIDATION")
print("================================")

print(
    "ServiceCategory matches:",
    expected_service.equals(normalized["ServiceCategory"])
)

print(
    "ChargeCategory matches:",
    expected_charge.equals(normalized["ChargeCategory"])
)

print("Unmapped ServiceCategory:", expected_service.isna().sum())
print("Unmapped ChargeCategory:", expected_charge.isna().sum())