import duckdb
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "processed" / "finopsflow.duckdb"

connection = duckdb.connect(str(DB_PATH))

query = """
SELECT
    ResourceId,
    ANY_VALUE(ResourceName) AS ResourceName,
    ANY_VALUE(x_ResourceGroupName) AS ResourceGroup,
    ANY_VALUE(RegionId) AS Region,
    COUNT(*) AS total_records,
    ROUND(SUM(BilledCost), 2) AS total_billed_cost
FROM azure_actual
WHERE ResourceId IS NOT NULL
GROUP BY ResourceId
ORDER BY total_billed_cost DESC
LIMIT 10;
"""

result = connection.execute(query).fetchdf()

print("\nTOP 10 AZURE RESOURCES BY COST (RESOURCE ID)")
print("============================================")
print(result.to_string(index=False))

connection.close()