import duckdb

con = duckdb.connect(
    "data/processed/finopsflow.duckdb",
    read_only=True
)

tables = [
    "stg_aws_billing",
    "stg_azure_actual",
    "stg_azure_amortized"
]

for table in tables:
    count = con.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count:,} rows")

con.close()