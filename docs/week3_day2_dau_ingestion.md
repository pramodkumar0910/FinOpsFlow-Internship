
# Week 3 - Day 2: DAU Data Ingestion

## Objective
Load, clean, validate and store SaaS user activity data.
Calculate daily distinct active-user counts (DAU).

## 1. Source Dataset
File: data/raw/dau/saas_activity_events.parquet

Total records: 690,316
Total columns: 6

Columns:
- event_id
- user_id
- event_timestamp
- event_type
- usage_points
- event_date

## 2. Data Cleaning and Validation

The following checks were performed:

| Validation | Result |
|---|---:|
| Duplicate event IDs | 0 |
| Duplicate complete rows | 0 |
| Invalid event types | 0 |
| Incorrect usage points | 0 |
| Date mismatches | 0 |
| Unknown user references | 0 |
| Missing values | 0 |

All validation checks passed.

## 3. Cleaned Parquet Dataset

Output:
data/processed/dau_clean.parquet

Clean records: 690,316

The original records were preserved because
all validation checks passed.

## 4. DuckDB Ingestion

Database:
data/processed/finopsflow.duckdb

Created table:
dau_activity_events

Records loaded: 690,316

## 5. Daily Active User Aggregation

Created table:
dau_daily_summary

Aggregation:
- Group records by event_date.
- Count distinct user_id for daily active users.
- Count total activity events.
- Sum usage_points.

Daily summary rows: 913

## 6. Final Validation

| Check | Result |
|---|---:|
| Activity records | 690,316 |
| Daily summary rows | 913 |
| Summary event total | 690,316 |
| Unique active users | 9,775 |
| Duplicate summary dates | 0 |

Final status: VALIDATION PASSED

## 7. Scripts Created

- src/clean_dau_data.py
- src/load_dau_to_duckdb.py
- src/validate_dau_ingestion.py

## 8. dbt Transformation

Registered `dau_activity_events` as a source in:

- finopsflow_dbt/models/sources.yml

Created the intermediate model:

- finopsflow_dbt/models/intermediate/int_daily_active_users.sql

The model calculates:
- Daily distinct active users.
- Total activity events per date.

Validation:
- dbt parse: Successful
- dbt run --select int_daily_active_users: Successful
- Model created as a DuckDB view.
- Daily records returned: 913
- Summed daily active users: 230,155
- Total events: 690,316

## 9. Conclusion

The SaaS activity dataset was successfully inspected,
validated, cleaned and stored in Parquet format.

The cleaned activity records were loaded into DuckDB,
and daily distinct active-user counts were calculated.

The activity records and daily summary were reconciled
successfully with no duplicate summary dates.
