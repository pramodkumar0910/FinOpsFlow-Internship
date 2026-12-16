
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# Make the generated dataset reproducible
random.seed(42)

# Output file location
OUTPUT_PATH = Path("data/raw/aws/aws_cur_sample.csv")

# AWS-style services and their sample billing rates
SERVICES = {
    "AmazonEC2": {
        "usage_types": ["BoxUsage:t3.medium", "BoxUsage:m5.large"],
        "operations": ["RunInstances"],
        "rate": 0.05
    },
    "AmazonS3": {
        "usage_types": ["TimedStorage-ByteHrs", "Requests-Tier1"],
        "operations": ["StandardStorage", "PutObject"],
        "rate": 0.02
    },
    "AmazonRDS": {
        "usage_types": ["InstanceUsage:db.t3.medium"],
        "operations": ["CreateDBInstance"],
        "rate": 0.08
    },
    "AWSLambda": {
        "usage_types": ["Lambda-GB-Second", "Requests"],
        "operations": ["Invoke"],
        "rate": 0.00002
    },
    "AmazonEBS": {
        "usage_types": ["VolumeUsage.gp3"],
        "operations": ["CreateVolume"],
        "rate": 0.10
    }
}

REGIONS = [
    "us-east-1",
    "us-west-2",
    "ap-south-1",
    "eu-west-1"
]

# Number of billing records to generate
NUMBER_OF_RECORDS = 10000

# Start date for the sample billing period
START_DATE = datetime(2026, 11, 1)

# Create output directory if it does not exist
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# AWS CUR-style column names
FIELDNAMES = [
    "identity/LineItemId",
    "bill/BillingPeriodStartDate",
    "bill/BillingPeriodEndDate",
    "lineItem/UsageStartDate",
    "lineItem/UsageEndDate",
    "lineItem/ProductCode",
    "lineItem/UsageType",
    "lineItem/Operation",
    "lineItem/UsageAmount",
    "lineItem/UnblendedRate",
    "lineItem/UnblendedCost",
    "lineItem/LineItemType",
    "lineItem/CurrencyCode",
    "product/region",
    "product/ProductName",
    "lineItem/UsageAccountId"
]

# Generate the billing records
with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
    writer.writeheader()

    for record_number in range(1, NUMBER_OF_RECORDS + 1):

        service_name = random.choice(list(SERVICES.keys()))
        service = SERVICES[service_name]

        usage_type = random.choice(service["usage_types"])
        operation = random.choice(service["operations"])
        region = random.choice(REGIONS)

        usage_start = START_DATE + timedelta(
            days=random.randint(0, 29),
            hours=random.randint(0, 23)
        )

        usage_end = usage_start + timedelta(hours=1)

        usage_amount = round(random.uniform(1, 100), 4)
        rate = service["rate"]

        cost = round(usage_amount * rate, 6)

        record = {
            "identity/LineItemId": f"SYNTHETIC-LINE-{record_number:06d}",
            "bill/BillingPeriodStartDate": "2026-11-01",
            "bill/BillingPeriodEndDate": "2026-12-01",
            "lineItem/UsageStartDate": usage_start.isoformat(),
            "lineItem/UsageEndDate": usage_end.isoformat(),
            "lineItem/ProductCode": service_name,
            "lineItem/UsageType": usage_type,
            "lineItem/Operation": operation,
            "lineItem/UsageAmount": usage_amount,
            "lineItem/UnblendedRate": rate,
            "lineItem/UnblendedCost": cost,
            "lineItem/LineItemType": "Usage",
            "lineItem/CurrencyCode": "USD",
            "product/region": region,
            "product/ProductName": service_name,
            "lineItem/UsageAccountId": "SYNTHETIC-ACCOUNT-001"
        }

        writer.writerow(record)

print("Synthetic AWS CUR dataset generated successfully!")
print("File location:", OUTPUT_PATH)
print("Total records:", NUMBER_OF_RECORDS)
