from pathlib import Path
import numpy as np
import pandas as pd

# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw" / "dau"

START_DATE = pd.Timestamp("2024-06-01")
END_DATE = pd.Timestamp("2026-11-30")

TOTAL_USERS = 10_000
RANDOM_SEED = 42

rng = np.random.default_rng(RANDOM_SEED)


# --------------------------------------------------
# 2. GENERATE SIMULATED USERS
# --------------------------------------------------

def generate_users():
    """Generate reproducible synthetic SaaS user records."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    date_range_days = (END_DATE - START_DATE).days

    signup_offsets = rng.integers(
        0,
        date_range_days + 1,
        size=TOTAL_USERS
    )

    signup_dates = START_DATE + pd.to_timedelta(
        signup_offsets,
        unit="D"
    )

    countries = rng.choice(
        ["India", "USA", "UK", "Germany", "Canada", "Australia"],
        size=TOTAL_USERS,
        p=[0.45, 0.20, 0.10, 0.08, 0.09, 0.08]
    )

    users = pd.DataFrame({
        "user_id": [
            f"USR{number:05d}"
            for number in range(1, TOTAL_USERS + 1)
        ],
        "signup_date": signup_dates,
        "country": countries,
        "created_at": signup_dates + pd.to_timedelta(
            rng.integers(0, 86400, size=TOTAL_USERS),
            unit="s"
        )
    })

    output_file = OUTPUT_DIR / "saas_users.parquet"

    users.to_parquet(
        output_file,
        index=False,
        compression="snappy"
    )

    print("\nUSER GENERATION COMPLETED")
    print("-------------------------")
    print(f"Total users: {len(users):,}")
    print(f"Unique user IDs: {users['user_id'].nunique():,}")
    print(f"Signup range: {users['signup_date'].min().date()} to "
          f"{users['signup_date'].max().date()}")
    print(f"Output: {output_file}")

    return users



# --------------------------------------------------
# 3. GENERATE SAAS SUBSCRIPTION PLANS
# --------------------------------------------------

def generate_plans():
    """Create the simulated Free and Premium plans."""

    plans = pd.DataFrame({
        "plan_id": ["PLAN_FREE", "PLAN_PREMIUM"],
        "plan_name": ["Free", "Premium"],
        "monthly_price": [0.00, 19.99],
        "billing_period": ["Monthly", "Monthly"]
    })

    output_file = OUTPUT_DIR / "saas_plans.parquet"

    plans.to_parquet(
        output_file,
        index=False,
        compression="snappy"
    )

    print("\nPLAN GENERATION COMPLETED")
    print("-------------------------")
    print(plans.to_string(index=False))
    print(f"Output: {output_file}")

    return plans





# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------
# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

# --------------------------------------------------
# 4. GENERATE SUBSCRIPTION HISTORY
# --------------------------------------------------

def generate_subscriptions(users):
    """Generate Premium upgrades, cancellations and re-subscriptions."""

    records = []
    subscription_number = 1

    # Exactly 30% of users will subscribe at least once.
    premium_user_count = int(TOTAL_USERS * 0.30)

    selected_users = rng.choice(
        users["user_id"].to_numpy(),
        size=premium_user_count,
        replace=False
    )

    users_lookup = users.set_index("user_id")

    for user_id in selected_users:

        signup_date = users_lookup.loc[user_id, "signup_date"]
        signup_date = pd.Timestamp(signup_date)

        # First Premium subscription starts after signup.
        available_days = (END_DATE - signup_date).days

        if available_days < 0:
            continue

        first_offset = int(rng.integers(0, available_days + 1))
        start_date = signup_date + pd.Timedelta(days=first_offset)

        # Most users have one subscription; some re-subscribe.
        subscription_count = (
            2 if rng.random() < 0.25 else 1
        )

        for period_number in range(subscription_count):

            if period_number > 0:
                # Re-subscribe after a cancellation gap.
                gap_days = int(rng.integers(15, 91))
                start_date = previous_end + pd.Timedelta(days=gap_days)

                if start_date > END_DATE:
                    break

            remaining_days = (END_DATE - start_date).days

            # Simulate a subscription duration.
            duration = int(rng.integers(30, 181))

            if duration > remaining_days:
                # Still active at the end of the simulation.
                end_date = pd.NaT
                status = "active"
                previous_end = END_DATE
            else:
                end_date = start_date + pd.Timedelta(days=duration)
                status = "cancelled"
                previous_end = end_date

            records.append({
                "subscription_id": f"SUB{subscription_number:06d}",
                "user_id": user_id,
                "plan_id": "PLAN_PREMIUM",
                "start_date": start_date,
                "end_date": end_date,
                "status": status
            })

            subscription_number += 1

            if status == "active":
                break

    subscriptions = pd.DataFrame(records)

    output_file = OUTPUT_DIR / "saas_subscriptions.parquet"

    subscriptions.to_parquet(
        output_file,
        index=False,
        compression="snappy"
    )

    print("\nSUBSCRIPTION GENERATION COMPLETED")
    print("---------------------------------")
    print(f"Subscription records: {len(subscriptions):,}")
    print(f"Unique Premium users: {subscriptions['user_id'].nunique():,}")
    print(f"Active subscriptions: {(subscriptions['status'] == 'active').sum():,}")
    print(f"Cancelled subscriptions: {(subscriptions['status'] == 'cancelled').sum():,}")
    print(f"Output: {output_file}")

    return subscriptions

# --------------------------------------------------
# 5. GENERATE SAAS ACTIVITY EVENTS
# --------------------------------------------------

def generate_activity_events(users):
    """Generate reproducible synthetic SaaS activity events."""

    import pyarrow as pa
    import pyarrow.parquet as pq

    print("\nGENERATING SAAS ACTIVITY EVENTS")
    print("--------------------------------")

    events_output = OUTPUT_DIR / "saas_activity_events.parquet"

    # Activity event weights (simulated usage points).
    event_types = [
        "login",
        "api_request",
        "file_upload",
        "file_download",
        "compute_task"
    ]

    event_weights = np.array([1, 2, 3, 3, 5])

    # Convert users into a date-indexable DataFrame.
    users = users.copy()
    users["signup_date"] = pd.to_datetime(users["signup_date"])

    # Remove an old output file before regeneration.
    if events_output.exists():
        events_output.unlink()

    writer = None
    total_events = 0
    total_active_user_days = 0

    # Generate one month at a time.
    month_starts = pd.date_range(
        START_DATE,
        END_DATE,
        freq="MS"
    )

    for month_start in month_starts:

        month_end = min(
            month_start + pd.offsets.MonthEnd(0),
            END_DATE
        )

        month_records = []

        for activity_date in pd.date_range(
            month_start,
            month_end,
            freq="D"
        ):

            # A user cannot be active before signup.
            eligible_users = users.loc[
                users["signup_date"] <= activity_date,
                "user_id"
            ].to_numpy()

            if len(eligible_users) == 0:
                continue

            # Approximately 5% of eligible users are active daily.
            active_count = max(
                1,
                int(round(len(eligible_users) * 0.05))
            )

            active_users = rng.choice(
                eligible_users,
                size=min(active_count, len(eligible_users)),
                replace=False
            )

            total_active_user_days += len(active_users)

            for user_id in active_users:

                # Each active user generates 2–4 events.
                event_count = int(rng.integers(2, 5))

                selected_types = rng.choice(
                    event_types,
                    size=event_count,
                    replace=True
                )

                for event_type in selected_types:

                    usage_points = int(
                        event_weights[event_types.index(event_type)]
                    )

                    seconds = int(rng.integers(0, 86400))

                    event_timestamp = (
                        activity_date
                        + pd.Timedelta(seconds=seconds)
                    )

                    month_records.append({
                        "event_id": f"EVT{total_events + len(month_records) + 1:09d}",
                        "user_id": user_id,
                        "event_timestamp": event_timestamp,
                        "event_type": event_type,
                        "usage_points": usage_points,
                        "event_date": activity_date
                    })

        if month_records:

            month_df = pd.DataFrame(month_records)

            table = pa.Table.from_pandas(
                month_df,
                preserve_index=False
            )

            if writer is None:
                writer = pq.ParquetWriter(
                    events_output,
                    table.schema,
                    compression="snappy"
                )

            writer.write_table(table)

            total_events += len(month_df)

            print(
                f"{month_start.strftime('%Y-%m')}: "
                f"{len(month_df):,} events generated"
            )

    if writer is not None:
        writer.close()

    print("\nACTIVITY EVENT GENERATION COMPLETED")
    print("-----------------------------------")
    print(f"Total events: {total_events:,}")
    print(f"Active user-days: {total_active_user_days:,}")
    print(f"Output: {events_output}")

    return events_output


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":
    users = generate_users()
    generate_plans()
    subscriptions = generate_subscriptions(users)
    generate_activity_events(users)
