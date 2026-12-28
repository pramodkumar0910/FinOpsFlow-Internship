
from pathlib import Path

import pandas as pd


# 1. Define input and output paths
INPUT_FILE = Path("data/raw/dau/saas_activity_events.parquet")
OUTPUT_FILE = Path("data/processed/dau_clean.parquet")


def main():

    print("Loading DAU activity dataset...")

    # 2. Load original activity data
    df = pd.read_parquet(INPUT_FILE)

    print(f"Original records: {len(df)}")

    # 3. Validate duplicate event IDs
    assert df["event_id"].is_unique, "Duplicate event IDs found"

    # 4. Validate event types and usage points
    expected_points = {
        "login": 1,
        "api_request": 2,
        "file_upload": 3,
        "file_download": 3,
        "compute_task": 5,
    }

    assert df["event_type"].isin(expected_points).all(), (
        "Invalid event types found"
    )

    expected = df["event_type"].map(expected_points)

    assert (df["usage_points"] == expected).all(), (
        "Incorrect usage points found"
    )

    # 5. Validate activity dates
    assert (
        df["event_date"].dt.date == df["event_timestamp"].dt.date
    ).all(), "Event date mismatches found"

    # 6. Validate user references
    users = pd.read_parquet(
        "data/raw/dau/saas_users.parquet",
        columns=["user_id"],
    )

    known_users = set(users["user_id"])

    assert df["user_id"].isin(known_users).all(), (
        "Unknown user references found"
    )

    # 7. Standardize event_date as a date
    df["event_date"] = df["event_date"].dt.date

    # 8. Save cleaned dataset
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    df.to_parquet(
        OUTPUT_FILE,
        index=False,
        engine="pyarrow",
    )

    print("\nDAU cleaning completed successfully!")
    print(f"Clean records: {len(df)}")
    print(f"Unique active users: {df['user_id'].nunique()}")
    print(f"Output file: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
