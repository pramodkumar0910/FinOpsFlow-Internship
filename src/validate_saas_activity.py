from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw" / "dau"

users = pd.read_parquet(DATA_DIR / "saas_users.parquet")
events = pd.read_parquet(DATA_DIR / "saas_activity_events.parquet")

errors = []

expected_weights = {
    "login": 1,
    "api_request": 2,
    "file_upload": 3,
    "file_download": 3,
    "compute_task": 5
}

# 1. Duplicate event IDs
duplicate_ids = events["event_id"].duplicated().sum()
if duplicate_ids:
    errors.append(f"Duplicate event IDs: {duplicate_ids}")

# 2. Unknown users
unknown_users = set(events["user_id"]) - set(users["user_id"])
if unknown_users:
    errors.append(f"Unknown users: {len(unknown_users)}")

# 3. Activity before signup
signup_lookup = users.set_index("user_id")["signup_date"]
event_signup_dates = events["user_id"].map(signup_lookup)

before_signup = (
    events["event_date"] < event_signup_dates
).sum()

if before_signup:
    errors.append(f"Events before signup: {before_signup}")

# 4. Valid event types
invalid_types = ~events["event_type"].isin(expected_weights)
if invalid_types.any():
    errors.append(f"Invalid event types: {invalid_types.sum()}")

# 5. Correct usage points
expected_points = events["event_type"].map(expected_weights)
wrong_weights = (
    events["usage_points"] != expected_points
).sum()

if wrong_weights:
    errors.append(f"Incorrect usage-point values: {wrong_weights}")

# 6. Event date must match timestamp date
timestamp_dates = pd.to_datetime(
    events["event_timestamp"]
).dt.date

stored_dates = pd.to_datetime(
    events["event_date"]
).dt.date

date_mismatches = (timestamp_dates != stored_dates).sum()

if date_mismatches:
    errors.append(f"Event date mismatches: {date_mismatches}")

# 7. Each active user should have 2–4 events per day
daily_events = (
    events.groupby(["user_id", "event_date"])
    .size()
)

invalid_daily_counts = (
    (daily_events < 2) | (daily_events > 4)
).sum()

if invalid_daily_counts:
    errors.append(
        f"Invalid user-day event counts: {invalid_daily_counts}"
    )

print("\nACTIVITY DATA QUALITY REPORT")
print("-----------------------------")
print(f"Total users: {len(users):,}")
print(f"Total events: {len(events):,}")
print(f"Unique event IDs: {events['event_id'].nunique():,}")
print(f"Active user-days: {len(daily_events):,}")
print(f"Unknown users: {len(unknown_users):,}")
print(f"Events before signup: {before_signup:,}")
print(f"Invalid event types: {invalid_types.sum():,}")
print(f"Incorrect usage points: {wrong_weights:,}")
print(f"Date mismatches: {date_mismatches:,}")
print(f"Invalid user-day event counts: {invalid_daily_counts:,}")

print("\nEVENT TYPE DISTRIBUTION")
print(events["event_type"].value_counts().to_string())

if errors:
    print("\nVALIDATION FAILED")
    for error in errors:
        print("-", error)
    raise SystemExit(1)

print("\nVALIDATION PASSED")
