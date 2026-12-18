
import duckdb
from pathlib import Path

# Project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# DuckDB database location
DB_PATH = PROJECT_DIR / "data" / "processed" / "finopsflow.duckdb"

# Normalized Parquet files
AWS_FILE = PROJECT_DIR / "data" / "processed" / "aws_focus_normalized.parquet"

AZURE_ACTUAL_FILE = (
    PROJECT_DIR / "data" / "processed" / "azure_actual_focus_normalized.parquet"
)

AZURE_AMORTIZED_FILE = (
    PROJECT_DIR / "data" / "processed" / "azure_amortized_focus_normalized.parquet"
)

# Connect to DuckDB
connection = duckdb.connect(str(DB_PATH))

# Load each Parquet file into a separate table
datasets = {
    "aws_billing": AWS_FILE,
    "azure_actual": AZURE_ACTUAL_FILE,
    "azure_amortized": AZURE_AMORTIZED_FILE
}

for table_name, file_path in datasets.items():

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if table_name == "aws_billing":
        connection.execute(
        """
        CREATE OR REPLACE TABLE aws_billing AS
        SELECT * REPLACE (
            CAST(Publisher AS VARCHAR) AS Publisher,
            CAST(ResourceId AS VARCHAR) AS ResourceId,
            CAST(ResourceName AS VARCHAR) AS ResourceName
        )
        FROM read_parquet(?)
        """,
        [str(file_path)]
    )
    else:
       connection.execute(
        f"""
        CREATE OR REPLACE TABLE {table_name} AS
        SELECT * FROM read_parquet(?)
        """,
        [str(file_path)]
       )

    count = connection.execute(
        f"SELECT COUNT(*) FROM {table_name}"
    ).fetchone()[0]

    print(f"{table_name}: {count} records loaded")

connection.close()

print("\nDuckDB loading completed successfully!")
