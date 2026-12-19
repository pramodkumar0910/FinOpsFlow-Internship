
import duckdb
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "processed" / "finopsflow.duckdb"

connection = duckdb.connect(str(DB_PATH))

query = """
SELECT
    ServiceName,
    COUNT(*) AS total_records,
    ROUND(SUM(BilledCost), 2) AS total_billed_cost,
    ROUND(SUM(PricingQuantity), 2) AS total_pricing_quantity,
    PricingUnit,
    MIN(ChargePeriodStart) AS first_charge_date,
    MAX(ChargePeriodStart) AS last_charge_date
FROM azure_actual
WHERE ServiceName LIKE 'Fabric Capacity%'
GROUP BY ServiceName, PricingUnit
ORDER BY total_billed_cost DESC;
"""

result = connection.execute(query).fetchdf()

print("\nFABRIC CAPACITY COMPARISON")
print("==========================")

for _, row in result.iterrows():
    print("\nService:", row["ServiceName"])
    print("Records:", row["total_records"])
    print("Billed Cost: $", row["total_billed_cost"])
    print("Pricing Quantity:", row["total_pricing_quantity"])
    print("Pricing Unit:", row["PricingUnit"])
    print("First Charge Date:", row["first_charge_date"])
    print("Last Charge Date:", row["last_charge_date"])

connection.close()
