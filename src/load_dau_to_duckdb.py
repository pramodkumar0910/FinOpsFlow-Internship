
import duckdb

DATABASE = "data/processed/finopsflow.duckdb"
PARQUET_FILE = "data/processed/dau_clean.parquet"

# Connect to existing DuckDB database
db = duckdb.connect(DATABASE)

# Load cleaned Parquet data into DuckDB
db.execute("""
    CREATE OR REPLACE TABLE dau_activity_events AS
    SELECT *
    FROM read_parquet(?)
""", [PARQUET_FILE])

print("DAU table created successfully!")

# Verify loaded data
result = db.execute("""
    SELECT
        COUNT(*) AS total_records,
        COUNT(DISTINCT user_id) AS unique_users,
        COUNT(DISTINCT event_date) AS active_dates
    FROM dau_activity_events
""").fetchdf()

print(result.to_string(index=False))

db.close()
