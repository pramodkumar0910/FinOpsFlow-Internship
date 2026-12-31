import duckdb
from pathlib import Path

DB_PATH = "data/processed/finopsflow.duckdb"
AWS_FILE = "data/raw/focus/focus_sample_100000.csv"
OUTPUT_FILE = "data/processed/resource_daily_costs.parquet"


def main():
    if not Path(DB_PATH).exists():
        raise FileNotFoundError(DB_PATH)

    if not Path(AWS_FILE).exists():
        raise FileNotFoundError(AWS_FILE)

    con = duckdb.connect(DB_PATH)

    try:
        print("Creating resource-level daily cost aggregation...")

        con.execute(f"""
            CREATE OR REPLACE TABLE resource_daily_costs AS

            SELECT
                'AWS' AS Provider,
                ResourceId,
                CAST(ChargePeriodStart AS DATE) AS BillingDate,
                SUM(EffectiveCost) AS DailyEffectiveCost,
                COUNT(*) AS BillingRecords
            FROM read_csv_auto('{AWS_FILE}', header = true)
            WHERE ProviderName = 'AWS'
              AND ResourceId IS NOT NULL
              AND TRIM(ResourceId) <> ''
              AND ChargePeriodStart IS NOT NULL
            GROUP BY ResourceId, CAST(ChargePeriodStart AS DATE)

            UNION ALL

            SELECT
                'Azure' AS Provider,
                ResourceId,
                CAST(ChargePeriodStart AS DATE) AS BillingDate,
                SUM(EffectiveCost) AS DailyEffectiveCost,
                COUNT(*) AS BillingRecords
            FROM azure_amortized
            WHERE ResourceId IS NOT NULL
              AND TRIM(ResourceId) <> ''
              AND ChargePeriodStart IS NOT NULL
            GROUP BY ResourceId, CAST(ChargePeriodStart AS DATE)
        """)

        Path(OUTPUT_FILE).parent.mkdir(parents=True, exist_ok=True)

        con.execute(f"""
            COPY resource_daily_costs
            TO '{OUTPUT_FILE}'
            (FORMAT PARQUET)
        """)

        summary = con.execute("""
            SELECT
                Provider,
                COUNT(*) AS resource_day_records,
                COUNT(DISTINCT ResourceId) AS unique_resources,
                SUM(BillingRecords) AS source_records,
                ROUND(SUM(DailyEffectiveCost), 2) AS net_effective_cost
            FROM resource_daily_costs
            GROUP BY Provider
            ORDER BY Provider
        """).fetchdf()

        print("\nRESOURCE DAILY COST SUMMARY")
        print(summary.to_string(index=False))

        print("\nParquet output:", OUTPUT_FILE)

    finally:
        con.close()


if __name__ == "__main__":
    main()
