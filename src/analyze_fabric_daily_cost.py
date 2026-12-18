
import duckdb
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "processed" / "finopsflow.duckdb"

connection = duckdb.connect(str(DB_PATH))

query = """
SELECT
    CAST(ChargePeriodStart AS DATE) AS charge_date,
    ROUND(SUM(BilledCost), 2) AS daily_billed_cost,
    ROUND(SUM(PricingQuantity), 2) AS daily_pricing_quantity,
    ROUND(
        SUM(BilledCost) / NULLIF(SUM(PricingQuantity), 0),
        4
    ) AS cost_per_unit
FROM azure_actual
WHERE ServiceName =
    'Fabric Capacity - Available Capacity Usage - CU - US West 2'
GROUP BY CAST(ChargePeriodStart AS DATE)
ORDER BY charge_date;
"""

result = connection.execute(query).fetchdf()

print("\nFABRIC CAPACITY DAILY COST ANALYSIS")
print("===================================")
print(result.to_string(index=False))

connection.close()
