
from pathlib import Path

import duckdb
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware


# Project and database paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "processed" / "finopsflow.duckdb"

app = FastAPI(
    title="FinOpsFlow API",
    description="API for the FinOpsFlow Cloud Cost Analytics Dashboard",
    version="1.0.0",
)

# Allow the dashboard frontend to communicate with this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def run_query(query: str):
    """Execute a read-only query and return rows as dictionaries."""
    try:
        with duckdb.connect(str(DB_PATH), read_only=True) as connection:
            result = connection.execute(query)
            columns = [item[0] for item in result.description]
            return [
                dict(zip(columns, row))
                for row in result.fetchall()
            ]
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Database query failed: {error}",
        )


@app.get("/")
def home():
    return {
        "message": "Welcome to FinOpsFlow API",
        "status": "running",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "database_exists": DB_PATH.exists(),
    }


@app.get("/api/daily-costs")
def daily_costs():
    return run_query("""
        SELECT
            cost_date,
            provider,
            SUM(total_effective_cost) AS effective_cost
        FROM daily_cost_aggregation
        WHERE source_dataset IN ('AWS', 'Azure Amortized')
        GROUP BY cost_date, provider
        ORDER BY cost_date
    """)


@app.get("/api/provider-costs")
def provider_costs():
    return run_query("""
        SELECT
            provider,
            SUM(total_effective_cost) AS effective_cost
        FROM daily_cost_aggregation
        WHERE source_dataset IN ('AWS', 'Azure Amortized')
        GROUP BY provider
        ORDER BY provider
    """)


@app.get("/api/service-costs")
def service_costs():
    return run_query("""
        SELECT
            service_category,
            provider,
            SUM(total_effective_cost) AS effective_cost
        FROM service_category_cost_aggregation
        WHERE source_dataset IN ('AWS', 'Azure Amortized')
        GROUP BY service_category, provider
        ORDER BY effective_cost DESC
    """)


@app.get("/api/account-costs")
def account_costs():
    return run_query("""
        SELECT
            account_id,
            provider,
            SUM(total_effective_cost) AS effective_cost
        FROM account_cost_aggregation
        WHERE source_dataset IN ('AWS', 'Azure Amortized')
        GROUP BY account_id, provider
        ORDER BY effective_cost DESC
    """)



@app.get("/api/daily-unit-economics")
def daily_unit_economics():
    return run_query("""
        SELECT *
        FROM daily_unit_economics
        ORDER BY cost_date, provider
    """)


@app.get("/api/monthly-unit-economics")
def monthly_unit_economics():
    return run_query("""
        SELECT *
        FROM monthly_unit_economics
        ORDER BY cost_month, provider
    """)


@app.get("/api/dau")
def daily_active_users():
    return run_query("""
        SELECT *
        FROM int_daily_active_users
        ORDER BY event_date
    """)
