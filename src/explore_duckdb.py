
import duckdb
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "processed" / "finopsflow.duckdb"

connection = duckdb.connect(str(DB_PATH))

# Display table names
print("\nDATABASE TABLES")
print("================")

tables = connection.execute("SHOW TABLES").fetchall()

for table in tables:
    print(table[0])

# Display record counts
print("\nRECORD COUNTS")
print("==============")

for table in tables:
    table_name = table[0]

    count = connection.execute(
        f"SELECT COUNT(*) FROM {table_name}"
    ).fetchone()[0]

    print(f"{table_name}: {count}")

# Display AWS table structure
print("\nAWS TABLE STRUCTURE")
print("====================")

schema = connection.execute(
    "DESCRIBE aws_billing"
).fetchdf()

print(schema)

connection.close()
