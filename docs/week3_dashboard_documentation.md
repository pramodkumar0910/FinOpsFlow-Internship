
# FinOpsFlow – Week 3 Dashboard Documentation

## 1. Overview

FinOpsFlow is a cloud cost analytics project that combines AWS and Azure billing data with simulated SaaS user activity data.

The dashboard provides visual insights into cloud spending, provider costs, service-category costs, account-level costs, daily active users, and cost per active user.

## 2. Technology Stack

- Python 3.12
- FastAPI – Backend API
- Uvicorn – API server
- DuckDB – Analytical database
- dbt – Data transformation
- HTML and CSS – Dashboard structure and styling
- JavaScript – Dashboard data handling
- Chart.js – Data visualization

## 3. Architecture

1. AWS and Azure billing datasets are processed.
2. Simulated SaaS telemetry provides user activity information.
3. DuckDB stores the processed datasets and analytical tables.
4. dbt transforms the data into staging, intermediate, and mart models.
5. FastAPI reads the analytical data from DuckDB.
6. The dashboard fetches data through API endpoints.
7. Chart.js displays the results.

## 4. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | API root |
| GET | /health | API health check |
| GET | /api/daily-costs | Daily cloud spending |
| GET | /api/provider-costs | Provider cost comparison |
| GET | /api/service-costs | Service-category spending |
| GET | /api/daily-unit-economics | Daily cost per active user |
| GET | /api/monthly-unit-economics | Monthly cost per active user |
| GET | /api/dau | Daily active users |
| GET | /api/account-costs | Account-level spending |

## 5. Dashboard Visualizations

The dashboard includes:

1. Total Effective Cloud Cost KPI.
2. Number of Cloud Providers KPI.
3. Latest Simulated DAU KPI.
4. Average Daily Cost KPI.
5. Daily Cloud Spending.
6. Cost by Cloud Provider.
7. Cost by Service Category.
8. Daily Active Users (Simulated SaaS Telemetry).
9. Daily Cost per Active User.
10. Monthly Cost per Active User.
11. Monthly Cloud Spending.
12. Account-Level Spending.

## 6. Data Sources and Calculation Rules

- AWS billing data is used for AWS costs.
- Azure Amortized billing data is used for comparable Azure effective costs.
- Azure Actual BilledCost is not mixed with Azure Amortized EffectiveCost in the provider comparison.
- SaaS user activity data is simulated for analytical purposes.
- Shared Compute and Databases costs are allocated equally across distinct daily active users.
- When DAU is zero, per-user cost is NULL and the shared cost remains unallocated.

## 7. Verification Results

### Cloud Spending

| Metric | Verified Value |
|---|---:|
| Billing dates | 49 |
| Total effective cloud cost | $61,604.08 |
| Average daily cost per billing date | $1,257.23 |
| AWS effective cost | $25,563.48 |
| Microsoft effective cost | $36,040.60 |

### Daily Active Users

| Metric | Verified Value |
|---|---:|
| Active dates | 913 |
| First recorded date | 2024-06-01 |
| Latest recorded date | 2026-11-30 |
| Maximum DAU | 500 |
| Average DAU | 252.09 |
| Latest DAU | 500 |

### Monthly Unit Economics

| Provider | Month | Shared Cost | Active Users | Cost per Active User |
|---|---|---:|---:|---:|
| AWS | November 2026 | $13,164.82 | 7,704 | $1.7088 |
| Microsoft | June 2024 | $8,250.93 | 75 | $110.0124 |

## 8. Important Data Limitations

- AWS and Microsoft billing records cover different periods. AWS data covers November 2026, while Microsoft data covers June 2024. Their unit economics should not be interpreted as a same-period comparison.
- SaaS activity and user records are simulated, not actual customer telemetry.
- The AWS account identifier is synthetic.
- The average daily cost is calculated over 49 distinct dates containing billing records, not over every calendar date.
- Total provider spending includes more cost categories than the Compute and Databases costs used for unit economics allocation.

## 9. Running the Project

### Start the FastAPI backend

Open PowerShell in the project directory and activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Start the API:

```powershell
uvicorn src.api:app --reload
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### Open the dashboard

Open `dashboard/index.html` in a browser using Cursor's Open in Browser option or Live Server.

Keep the FastAPI server running while using the dashboard.

## 10. Conclusion

The Week 3 dashboard connects the DuckDB analytical database with a FastAPI backend and a Chart.js frontend. It presents cloud spending and simulated SaaS unit economics through interactive visualizations.
