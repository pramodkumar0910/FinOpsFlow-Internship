
import duckdb
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "processed" / "finopsflow.duckdb"

connection = duckdb.connect(str(DB_PATH))

query = """
SELECT
    Provider,
    ServiceCategory,
    COUNT(*) AS total_records,
    ROUND(SUM(BilledCost), 2) AS total_billed_cost
FROM (
    SELECT Provider, ServiceCategory, BilledCost
    FROM aws_billing

    UNION ALL

    SELECT Provider, ServiceCategory, BilledCost
    FROM azure_actual
)
GROUP BY Provider, ServiceCategory
ORDER BY total_billed_cost DESC;
"""

result = connection.execute(query).fetchdf()

print("\nCLOUD SERVICE CATEGORY COST ANALYSIS")
print("====================================")
print(result)

connection.close()
