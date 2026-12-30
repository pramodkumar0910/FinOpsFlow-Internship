import duckdb

con = duckdb.connect(
    "data/processed/finopsflow.duckdb",
    read_only=True
)

result = con.execute("""
    WITH daily_totals AS (
        SELECT
            cost_date,
            SUM(total_effective_cost) AS daily_cost
        FROM daily_cost_aggregation
        WHERE source_dataset IN ('AWS', 'Azure Amortized')
        GROUP BY cost_date
    )
    SELECT
        COUNT(*) AS billing_dates,
        ROUND(SUM(daily_cost), 2) AS total_cloud_cost,
        ROUND(AVG(daily_cost), 2) AS average_daily_cost
    FROM daily_totals
""").fetchdf()

print("\nCLOUD SPENDING VERIFICATION")
print("===========================")
print(result.to_string(index=False))

con.close()