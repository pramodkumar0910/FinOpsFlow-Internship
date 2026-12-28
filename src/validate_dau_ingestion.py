
import duckdb

db = duckdb.connect(
    "data/processed/finopsflow.duckdb",
    read_only=True
)

# Check original event records
event_count = db.execute("""
    SELECT COUNT(*)
    FROM dau_activity_events
""").fetchone()[0]

# Check daily summary records
summary_count = db.execute("""
    SELECT COUNT(*)
    FROM dau_daily_summary
""").fetchone()[0]

# Verify event reconciliation
summary_events = db.execute("""
    SELECT SUM(total_events)
    FROM dau_daily_summary
""").fetchone()[0]

# Verify distinct user count
unique_users = db.execute("""
    SELECT COUNT(DISTINCT user_id)
    FROM dau_activity_events
""").fetchone()[0]

# Check duplicate dates in summary
duplicate_dates = db.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT event_date
        FROM dau_daily_summary
        GROUP BY event_date
        HAVING COUNT(*) > 1
    )
""").fetchone()[0]

print("DAU INGESTION VALIDATION")
print("------------------------")
print("Activity records:", event_count)
print("Daily summary rows:", summary_count)
print("Summary event total:", summary_events)
print("Unique active users:", unique_users)
print("Duplicate summary dates:", duplicate_dates)

assert event_count == summary_events
assert summary_count == 913
assert duplicate_dates == 0

print("\nVALIDATION PASSED!")

db.close()
