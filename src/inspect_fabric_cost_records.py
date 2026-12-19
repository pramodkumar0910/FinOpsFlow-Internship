
import duckdb
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "processed" / "finopsflow.duckdb"

connection = duckdb.connect(str(DB_PATH))

query = """
SELECT *
FROM azure_actual
WHERE ServiceCategory = 'Analytics'
  AND ServiceName LIKE 'Fabric Capacity%'
ORDER BY BilledCost DESC
LIMIT 10;
"""

result = connection.execute(query).fetchdf()

print("\nTOP 10 FABRIC CAPACITY BILLING RECORDS")
print("=====================================")
print(result.to_string(index=False))

connection.close()
