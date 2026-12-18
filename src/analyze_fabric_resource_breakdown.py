import duckdb
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "processed" / "finopsflow.duckdb"

connection = duckdb.connect(str(DB_PATH))

query = """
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
WHERE ResourceName = 'havencapacity'
GROUP BY ServiceName
ORDER BY total_billed_cost DESC;
"""

result = connection.execute(query).fetchdf()

print("\nFABRIC CAPACITY UNIT COST ANALYSIS")
print("==================================")
print(result.to_string(index=False))

connection.close()