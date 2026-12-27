from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw" / "dau"

users = pd.read_parquet(DATA_DIR / "saas_users.parquet")
subscriptions = pd.read_parquet(DATA_DIR / "saas_subscriptions.parquet")

errors = []

# 1. Duplicate subscription IDs
if subscriptions["subscription_id"].duplicated().any():
    errors.append("Duplicate subscription IDs found.")

# 2. Unknown users
unknown_users = set(subscriptions["user_id"]) - set(users["user_id"])
if unknown_users:
    errors.append(f"Unknown users found: {len(unknown_users)}")

# 3. Invalid plan IDs
if not subscriptions["plan_id"].eq("PLAN_PREMIUM").all():
    errors.append("Unexpected plan IDs found.")

# 4. Subscription cannot start before signup
signup_lookup = users.set_index("user_id")["signup_date"]
check = subscriptions.copy()
check["signup_date"] = check["user_id"].map(signup_lookup)

if (check["start_date"] < check["signup_date"]).any():
    errors.append("Subscriptions starting before signup found.")

# 5. Invalid date ranges
invalid_dates = (
    subscriptions["end_date"].notna()
    & (subscriptions["end_date"] <= subscriptions["start_date"])
)
if invalid_dates.any():
    errors.append(f"Invalid date ranges found: {invalid_dates.sum()}")

# 6. Overlapping subscription periods
for user_id, group in subscriptions.groupby("user_id"):
    group = group.sort_values("start_date")

    previous_end = None

    for row in group.itertuples():
        current_start = row.start_date

        if previous_end is not None and current_start <= previous_end:
            errors.append(f"Overlapping subscription for {user_id}")
            break

        previous_end = (
            row.end_date
            if pd.notna(row.end_date)
            else pd.Timestamp.max
        )

print("\nSUBSCRIPTION DATA QUALITY REPORT")
print("--------------------------------")
print(f"Users: {len(users):,}")
print(f"Subscription records: {len(subscriptions):,}")
print(f"Unique Premium users: {subscriptions['user_id'].nunique():,}")
print(f"Duplicate subscription IDs: {subscriptions['subscription_id'].duplicated().sum():,}")
print(f"Unknown users: {len(unknown_users):,}")
print(f"Invalid date ranges: {invalid_dates.sum():,}")

if errors:
    print("\nVALIDATION FAILED")
    for error in errors:
        print("-", error)
    raise SystemExit(1)

print("\nVALIDATION PASSED")
