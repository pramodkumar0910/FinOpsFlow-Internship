
import duckdb
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "processed" / "finopsflow.duckdb"

connection = duckdb.connect(str(DB_PATH))
RESOURCE_NAME = "ahbtest2"
PREVIOUS_DATE = "2024-06-18"
CURRENT_DATE = "2024-06-19"

# Analysis 1: Cost breakdown by Fabric service
service_query = """
SELECT
    ServiceName,
    SUM(PricingQuantity) AS total_quantity,
    ANY_VALUE(PricingUnit) AS pricing_unit,
    ROUND(SUM(BilledCost), 2) AS total_billed_cost,
    ROUND(
        SUM(BilledCost) / NULLIF(SUM(PricingQuantity), 0),
        4
    ) AS cost_per_unit
FROM azure_actual
WHERE ResourceName = ?
GROUP BY ServiceName
ORDER BY total_billed_cost DESC;
"""

# Analysis 2: Daily cost and consumption
daily_query = """
SELECT
    CAST(ChargePeriodStart AS DATE) AS usage_date,
    COUNT(*) AS total_records,
    ROUND(SUM(BilledCost), 2) AS total_cost
FROM azure_actual
WHERE ResourceName = ?
GROUP BY CAST(ChargePeriodStart AS DATE)
ORDER BY usage_date;
"""

summary_query = """
SELECT
    COUNT(*) AS total_records,
    ROUND(SUM(BilledCost), 2) AS total_billed_cost,
    COUNT(DISTINCT ServiceName) AS total_services,
    MIN(ChargePeriodStart)::DATE AS first_usage_date,
    MAX(ChargePeriodStart)::DATE AS last_usage_date
FROM azure_actual
WHERE ResourceName = ?;
"""



service_result = connection.execute(
    service_query, [RESOURCE_NAME]
).fetchdf()

daily_result = connection.execute(
    daily_query, [RESOURCE_NAME]
).fetchdf()

summary_result = connection.execute(
    summary_query, [RESOURCE_NAME]
).fetchdf()


print("\nRESOURCE SERVICE COST BREAKDOWN")
print("=============================")
print(service_result.to_string(index=False))
if not service_result.empty:
    most_expensive_service = service_result.iloc[0]

    print("\nHIGHEST COST SERVICE")
    print("====================")
    print(f"Service: {most_expensive_service['ServiceName']}")
    print(f"Total cost: ${most_expensive_service['total_billed_cost']:.2f}")
else:
    print("No service cost data available.")

print("\nRESOURCE DAILY COST ANALYSIS")
print("=================================")
print(daily_result.to_string(index=False))

print("\nRESOURCE COST SUMMARY")
print("=====================")
print(summary_result.to_string(index=False))

# Generate daily cost chart
plt.figure(figsize=(12, 6))

plt.plot(
    daily_result["usage_date"],
    daily_result["total_cost"],
    marker="o"
)

plt.title(f"Daily Billed Cost - {RESOURCE_NAME}")
plt.xlabel("Usage Date")
plt.ylabel("Billed Cost (USD)")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()

# Generate daily record count chart
plt.figure(figsize=(12, 6))

plt.plot(
    daily_result["usage_date"],
    daily_result["total_records"],
    marker="o"
)

plt.title(f"Daily Billing Record Count - {RESOURCE_NAME}")
plt.xlabel("Usage Date")
plt.ylabel("Number of Billing Records")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()

chart_path = (
    PROJECT_DIR
    / "data"
    / "processed"
    / f"{RESOURCE_NAME}_daily_record_count.png"
)

plt.savefig(chart_path)
plt.close()

print(f"\nDaily record count chart saved to: {chart_path}")

chart_path = (
    PROJECT_DIR
    / "data"
    / "processed"
    / f"{RESOURCE_NAME}_daily_cost.png"
)

plt.savefig(chart_path)
plt.close()

print(f"\nDaily cost chart saved to: {chart_path}")

# Compare service costs on June 18 and June 19
comparison_query = """
SELECT
    CAST(ChargePeriodStart AS DATE) AS usage_date,
    ServiceName,
    COUNT(*) AS total_records,
    ROUND(SUM(BilledCost), 2) AS total_cost
FROM azure_actual
WHERE ResourceName = ?
  AND CAST(ChargePeriodStart AS DATE)
    IN (?, ?)
GROUP BY usage_date, ServiceName
ORDER BY usage_date, total_cost DESC;
"""

comparison_result = connection.execute(
    comparison_query,
    [RESOURCE_NAME, PREVIOUS_DATE, CURRENT_DATE]
).fetchdf()

print("\nSERVICE COST COMPARISON: JUNE 18 vs JUNE 19")
print(comparison_result.to_string(index=False))

# Compare service quantities on June 18 and June 19
quantity_comparison_query = """
SELECT
    CAST(ChargePeriodStart AS DATE) AS usage_date,
    ServiceName,
    PricingUnit,
    ROUND(SUM(PricingQuantity), 4) AS total_quantity,
    ROUND(SUM(BilledCost), 2) AS total_cost
FROM azure_actual
WHERE ResourceName = ?
  AND CAST(ChargePeriodStart AS DATE)
    IN (?, ?)
GROUP BY usage_date, ServiceName, PricingUnit
ORDER BY ServiceName, usage_date;
"""

quantity_result = connection.execute(
    quantity_comparison_query,
    [RESOURCE_NAME, PREVIOUS_DATE, CURRENT_DATE]
).fetchdf()

print("\nSERVICE QUANTITY COMPARISON: JUNE 18 vs JUNE 19")
print(quantity_result.to_string(index=False))

# Calculate daily cost reduction dynamically
daily_costs = daily_result.set_index("usage_date")["total_cost"]

previous_day = pd.Timestamp(PREVIOUS_DATE)
current_day = pd.Timestamp(CURRENT_DATE)

if previous_day not in daily_costs.index:
    print(f"Previous date {PREVIOUS_DATE} is not available.")
elif current_day not in daily_costs.index:
    print(f"Current date {CURRENT_DATE} is not available.")
else:
    previous_cost = daily_costs.loc[previous_day]
    current_cost = daily_costs.loc[current_day]

    cost_reduction = previous_cost - current_cost

    if previous_cost == 0:
        reduction_percentage = None
    else:
        reduction_percentage = (
            cost_reduction / previous_cost
        ) * 100

    print("\nDAILY COST REDUCTION")
    print("====================")
    print(f"Previous day cost: ${previous_cost:.2f}")
    print(f"Current day cost: ${current_cost:.2f}")
    print(f"Cost reduction: ${cost_reduction:.2f}")

    if reduction_percentage is not None:
        print(f"Reduction percentage: {reduction_percentage:.2f}%")
    else:
        print("Reduction percentage: Not available (previous cost is zero).")


connection.close()
