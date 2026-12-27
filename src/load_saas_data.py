import duckdb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "processed" / "finopsflow.duckdb"
DATA_DIR = PROJECT_ROOT / "data" / "raw" / "dau"

con = duckdb.connect(str(DB_PATH))

datasets = {
    "saas_users": "saas_users.parquet",
    "saas_plans": "saas_plans.parquet",
    "saas_subscriptions": "saas_subscriptions.parquet",
    "saas_activity_events": "saas_activity_events.parquet"
}

for table_name, file_name in datasets.items():

    file_path = DATA_DIR / file_name

    if not file_path.exists():
        raise FileNotFoundError(file_path)

    con.execute(
        f"""
        CREATE OR REPLACE TABLE {table_name} AS
        SELECT *
        FROM read_parquet(?)
        """,
        [str(file_path)]
    )

    count = con.execute(
        f"SELECT COUNT(*) FROM {table_name}"
    ).fetchone()[0]

    print(f"{table_name}: {count:,} rows loaded")

print("\nSAAS DATA LOADING COMPLETED")

print("\nDATABASE TABLES")
print(con.execute("SHOW TABLES").fetchdf().to_string(index=False))

con.close()
