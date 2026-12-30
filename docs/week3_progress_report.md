
# FinOpsFlow – Week 3 Progress Report

## 1. Project Overview

Week 3 focused on integrating simulated SaaS telemetry with cloud billing data, developing unit economics models, and building an interactive dashboard for cloud cost analysis.

The work covered data generation, data transformation, analytical modeling, API development, dashboard implementation, and verification.

## 2. Day-wise Progress

### Day 1 – SaaS Telemetry Data Generation

- Selected Option B: real AWS/Azure/FOCUS billing data with simulated SaaS telemetry.
- Generated simulated user, plan, subscription, and activity-event datasets.
- Generated 10,000 simulated users.
- Created 3,426 subscription records.
- Generated 690,316 activity events.
- Generated 230,155 active user-day records.
- Loaded datasets into DuckDB.
- Created dbt sources and staging models.

### Day 2 – DAU Data Processing

- Processed SaaS activity-event data.
- Generated cleaned Parquet datasets.
- Created DuckDB tables for activity events and daily summaries.
- Created and executed the `int_daily_active_users` dbt model.

### Day 3 – DAU dbt Models and Testing

- Created DAU-related dbt source and staging models.
- Standardized user activity records.
- Added uniqueness validation for user-date combinations.
- Executed dbt tests successfully: 7/7 passed.

### Day 4 – Unit Economics Intermediate Models

- Created `int_cloud_costs`.
- Created `int_daily_active_users`.
- Created `int_cost_per_active_user`.
- Implemented equal allocation of eligible shared Compute and Databases costs across distinct daily active users.

### Day 5 – Unit Economics Marts

- Created `daily_unit_economics`.
- Created `monthly_unit_economics`.
- Added schema, uniqueness, and allocation reconciliation tests.
- Verified that allocated and unallocated costs reconcile with eligible shared costs.
- Executed `dbt build --select +monthly_unit_economics` successfully.

### Day 6 – Dashboard Development

- Installed FastAPI and Uvicorn.
- Developed a Python API connected to DuckDB.
- Implemented endpoints for daily costs, provider costs, service costs, unit economics, DAU, and account costs.
- Created the HTML/CSS/JavaScript dashboard.
- Integrated Chart.js visualizations.
- Added KPI cards and charts for cloud spending, providers, service categories, DAU, and unit economics.

### Day 7 – Dashboard Completion and Verification

- Added monthly cloud spending visualization.
- Added account-level spending visualization.
- Verified cloud spending and DAU figures directly against DuckDB.
- Prepared dashboard documentation.
- Prepared this Week 3 progress report.

## 3. Key Results

### SaaS Telemetry

| Metric | Result |
|---|---:|
| Simulated users | 10,000 |
| Subscription records | 3,426 |
| Activity events | 690,316 |
| Active user-day records | 230,155 |

### Cloud Spending

| Metric | Result |
|---|---:|
| AWS effective cost | $25,563.48 |
| Microsoft effective cost | $36,040.60 |
| Total effective cloud cost | $61,604.08 |
| Billing dates | 49 |
| Average cost per billing date | $1,257.23 |

### Daily Active Users

| Metric | Result |
|---|---:|
| Active dates | 913 |
| Maximum DAU | 500 |
| Average DAU | 252.09 |
| Latest DAU | 500 |

### Monthly Unit Economics

| Provider | Month | Shared Cost | Active Users | Cost per Active User |
|---|---|---:|---:|---:|
| AWS | November 2026 | $13,164.82 | 7,704 | $1.7088 |
| Microsoft | June 2024 | $8,250.93 | 75 | $110.0124 |

## 4. Testing and Validation

- Environment verification completed.
- DuckDB data loading and analytical queries verified.
- DAU dbt tests: 7/7 passed.
- Unit economics dbt build: 35 passed, 0 warnings, 0 errors.
- FastAPI endpoints tested successfully with HTTP 200 responses.
- Dashboard charts and KPI cards tested in the browser.
- Cloud spending totals verified against DuckDB.
- DAU summary verified against the `int_daily_active_users` model.
- Zero-DAU allocation scenario tested: shared cost remained unallocated.

## 5. Dashboard Deliverables

The dashboard provides:

1. Total Effective Cloud Cost.
2. Number of Cloud Providers.
3. Latest Simulated DAU.
4. Average Daily Cost.
5. Daily Cloud Spending.
6. Cost by Cloud Provider.
7. Cost by Service Category.
8. Daily Active Users.
9. Daily Cost per Active User.
10. Monthly Cost per Active User.
11. Monthly Cloud Spending.
12. Account-Level Spending.

## 6. Important Limitations

- SaaS telemetry is simulated.
- AWS and Microsoft billing data cover different periods, so their unit economics are not a same-period comparison.
- The AWS account identifier is synthetic.
- The average daily spending figure uses 49 distinct billing dates.
- Unit economics allocation uses shared Compute and Databases costs, not total cloud spending.

## 7. Conclusion

Week 3 established an end-to-end analytical workflow connecting cloud billing datasets and simulated SaaS telemetry.

The project now includes dbt-based unit economics models, a DuckDB analytical database, a FastAPI backend, and an interactive dashboard.

The dashboard presents verified cloud spending, provider comparisons, service-category costs, account-level costs, daily active users, and cost-per-active-user metrics.
