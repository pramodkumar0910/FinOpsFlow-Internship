
import pandas as pd
from focus_mapping import FOCUS_MAPPING
from focus_mapping import CHARGE_CATEGORY_MAPPING

AWS_FILE = "data/processed/aws_cur_sample.parquet"
AZURE_FILE = "data/processed/azure_cost_actual.parquet"

aws = pd.read_parquet(AWS_FILE)
azure = pd.read_parquet(AZURE_FILE)

datasets = {
    "aws": aws,
    "azure": azure
}

print("\nFOCUS MAPPING VALIDATION")
print("========================")

for focus_column, details in FOCUS_MAPPING.items():
    print(f"\nFOCUS column: {focus_column}")

    for provider in ["aws", "azure"]:
        source = details[provider]

        if source is None:
            print(f"  {provider.upper()}: No source mapping defined")
            continue

        if "constant value" in source:
            print(f"  {provider.upper()}: Constant value - {source}")
            continue

        # Remove explanatory notes in parentheses.
        source_column = source.split(" (")[0]

        if source_column in datasets[provider].columns:
            print(f"  {provider.upper()}: VALID - {source_column}")
        else:
            print(f"  {provider.upper()}: NOT FOUND - {source_column}")

print("\nVALIDATION COMPLETED")

print("\nSOURCE CHARGE CATEGORY VALUES")
print("=============================")

print("\nAWS LineItemType:")
print(aws["lineItem/LineItemType"].value_counts(dropna=False))

print("\nAzure Actual ChargeType:")
print(azure["ChargeType"].value_counts(dropna=False))

print("\nAWS Currency:")
print(aws["lineItem/CurrencyCode"].value_counts(dropna=False))

print("\nAzure Currency:")
print(azure["BillingCurrencyCode"].value_counts(dropna=False))

print("\nCHARGE CATEGORY MAPPING VALIDATION")
print("==================================")

# Get the unique source values from each dataset.
aws_charge_values = aws["lineItem/LineItemType"].dropna().unique()
azure_charge_values = azure["ChargeType"].dropna().unique()

# Check AWS values.
print("\nAWS mapping results:")

for value in aws_charge_values:
    mapped_value = CHARGE_CATEGORY_MAPPING["aws"].get(value)

    if mapped_value:
        print(f"{value} -> {mapped_value}")
    else:
        print(f"{value} -> NOT MAPPED")

# Check Azure values.
print("\nAzure mapping results:")

for value in azure_charge_values:
    mapped_value = CHARGE_CATEGORY_MAPPING["azure"].get(value)

    if mapped_value:
        print(f"{value} -> {mapped_value}")
    else:
        print(f"{value} -> NOT MAPPED")

print("\nAWS SERVICE CATEGORY INPUTS")
print("===========================")

print("\nAWS Product Codes:")
print(aws["lineItem/ProductCode"].value_counts(dropna=False))

print("\nAWS Product Names:")
print(aws["product/ProductName"].value_counts(dropna=False))


print("\nAZURE SERVICE CATEGORY INPUTS")
print("=============================")

print("\nAzure Meter Categories:")
print(azure["MeterCategory"].value_counts(dropna=False).to_string())

print("\nAzure Consumed Services:")
print(azure["ConsumedService"].value_counts(dropna=False).head(30))

print("\nAzure Service Families:")
print(azure["ServiceFamily"].value_counts(dropna=False))
print("\nAZURE REMAINING SERVICE DETAILS")
print("===============================")

for category in azure["MeterCategory"].dropna().unique():
    print(f"\n{category}")
    rows = azure[azure["MeterCategory"] == category]

    print("ConsumedService:")
    print(rows["ConsumedService"].value_counts(dropna=False).head(5))

    print("ProductName:")
    print(rows["ProductName"].value_counts(dropna=False).head(5))
from focus_mapping import SERVICE_CATEGORY_MAPPING

FOCUS_SERVICE_CATEGORIES = {
    "AI and Machine Learning",
    "Analytics",
    "Business Applications",
    "Compute",
    "Databases",
    "Developer Tools",
    "Multicloud",
    "Identity",
    "Integration",
    "Internet of Things",
    "Management and Governance",
    "Media",
    "Migration",
    "Mobile",
    "Networking",
    "Security",
    "Storage",
    "Web",
    "Other"
}

print("\nSERVICE CATEGORY MAPPING VALIDATION")
print("====================================")

for provider, mapping in SERVICE_CATEGORY_MAPPING.items():
    print(f"\n{provider.upper()}:")

    invalid_categories = {
        category for category in mapping.values()
        if category not in FOCUS_SERVICE_CATEGORIES
    }

    if invalid_categories:
        print("INVALID FOCUS categories:", invalid_categories)
    else:
        print("All mapped categories use valid FOCUS values.")
    print("\nSERVICE CATEGORY SOURCE COVERAGE")
print("=================================")

# AWS source services
aws_services = set(aws["lineItem/ProductCode"].dropna().unique())
aws_mapped = set(SERVICE_CATEGORY_MAPPING["aws"].keys())

aws_unmapped = aws_services - aws_mapped

print("\nAWS:")
print("Total source services:", len(aws_services))
print("Mapped services:", len(aws_services & aws_mapped))
print("Unmapped services:", aws_unmapped if aws_unmapped else "None")


# Azure source services
azure_services = set(azure["MeterCategory"].dropna().unique())
azure_mapped = set(SERVICE_CATEGORY_MAPPING["azure"].keys())

azure_unmapped = azure_services - azure_mapped

print("\nAZURE:")
print("Total source categories:", len(azure_services))
print("Mapped categories:", len(azure_services & azure_mapped))
print("Unmapped categories:", azure_unmapped if azure_unmapped else "None")
print("\nAWS SERVICE CATEGORY DISTRIBUTION")
print("=================================")

aws["ServiceCategory"] = (
    aws["lineItem/ProductCode"]
    .map(SERVICE_CATEGORY_MAPPING["aws"])
)

print(aws["ServiceCategory"].value_counts(dropna=False))


print("\nAZURE SERVICE CATEGORY DISTRIBUTION")
print("===================================")

azure["ServiceCategory"] = (
    azure["MeterCategory"]
    .map(SERVICE_CATEGORY_MAPPING["azure"])
)

print(azure["ServiceCategory"].value_counts(dropna=False))


print("\nNULL CATEGORY VALIDATION")
print("========================")

print("AWS null categories:", aws["ServiceCategory"].isna().sum())
print("Azure null categories:", azure["ServiceCategory"].isna().sum())
