# FinOpsFlow

## Cloud Cost Intelligence and Unit Economics Engine

FinOpsFlow is a cloud cost analytics project designed to standardize AWS and Azure billing data, analyze cloud spending, and generate cost insights using the FinOps Open Cost and Usage Specification (FOCUS) approach.

The project combines data normalization, analytical transformations, automated data-quality checks, and ClickHouse performance benchmarking.

## Objectives

- Ingest and analyze cloud billing datasets.
- Standardize billing data using FOCUS-aligned structures.
- Combine cloud cost information from multiple providers.
- Build reusable analytical models for cost reporting.
- Support account-level, daily, and service-category cost analysis.
- Optimize large-scale monthly cost aggregation queries.
- Validate data quality and reconciliation through automated tests.

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data processing | Pandas, PyArrow |
| Analytical database | DuckDB |
| Query performance benchmarking | ClickHouse |
| Data transformation | dbt Core, dbt-duckdb |
| Data formats | CSV, Parquet |
| Version control | Git, GitHub |

## Data Sources

The project works with:

- AWS billing data.
- Azure Actual and Amortized billing data.
- FOCUS-format cloud billing data.
- Synthetic 10-million-row dataset for ClickHouse performance benchmarking.

Large raw datasets and local database files are excluded from Git to keep the repository manageable.

## Project Architecture

The analytical workflow follows these stages:

1. **Data ingestion:** Load cloud billing datasets.
2. **Normalization:** Standardize provider billing information into a common structure.
3. **Transformation:** Use dbt staging and intermediate models to prepare the data.
4. **Aggregation:** Generate analytical marts for account-level, daily, and service-category cost analysis.
5. **Validation:** Run automated data-quality tests and reconciliation checks.
6. **Performance optimization:** Benchmark ClickHouse aggregation queries and evaluate projection-based optimization.

## dbt Transformation Models

The dbt project contains seven models:

**Staging models**
- `stg_aws_billing`
- `stg_azure_actual`
- `stg_azure_amortized`

**Intermediate model**
- `int_cloud_costs`

**Mart models**
- `account_cost_aggregation`
- `daily_cost_aggregation`
- `service_category_cost_aggregation`

### dbt Build and Test Results

The latest full `dbt build` completed successfully:

| Metric | Result |
|---|---:|
| Models built | 7 |
| Data tests passed | 6 |
| Total operations passed | 13 |
| Warnings | 0 |
| Errors | 0 |

## ClickHouse Performance Optimization

The project uses a 10-million-row benchmark dataset to evaluate monthly cloud cost aggregation performance.

A ClickHouse projection named `monthly_costs_projection` was added to optimize monthly aggregation.

### Projection Benchmark Results

The final benchmark used three warm-up runs and 20 measured runs per configuration.

| Metric | Without Projection | With Projection |
|---|---:|---:|
| Average execution time | 0.7817 s | 0.2183 s |
| Median execution time | 0.7670 s | 0.2019 s |
| Minimum execution time | 0.6656 s | 0.1833 s |
| Maximum execution time | 1.1173 s | 0.3195 s |

**Key results:**
- 73.67% reduction in median execution time.
- 3.80× median speedup.
- All 20 measured projection-enabled executions completed below one second.

These results apply to the tested local environment and workload. The measurements include ClickHouse client startup and connection overhead.

Detailed results are available in `results/projection_benchmark.csv`.

## Documentation

| File | Description |
|---|---|
| `docs/FinOpsFlow_Technical_Report.md` | Complete technical report |
| `docs/normalization_audit.md` | Data normalization audit |
| `docs/dbt_transformation_pipeline.md` | dbt pipeline documentation |
| `docs/week2_progress_summary.md` | Project progress summary |
| `docs/benchmark/duckdb_vs_clickhouse.md` | Original database benchmark |
| `docs/evidence/` | Benchmark and dbt execution evidence |

## Repository Structure

```text
FinOpsFlow/
├── data/                       # Local datasets (not tracked)
├── docs/
│   ├── benchmark/
│   ├── evidence/
│   ├── FinOpsFlow_Technical_Report.md
│   ├── normalization_audit.md
│   ├── dbt_transformation_pipeline.md
│   └── week2_progress_summary.md
├── finopsflow_dbt/
│   ├── models/
│   │   ├── staging/
│   │   ├── intermediate/
│   │   └── marts/
│   ├── dbt_project.yml
│   └── ...
├── results/
│   ├── projection_benchmark.csv
│   └── projection_benchmark_preliminary.csv
├── scripts/
│   └── benchmark_projection.py
├── src/
├── .gitignore
└── README.md
```

## Running the dbt Pipeline

After setting up the Python environment, installing the required dbt dependencies, and configuring the DuckDB profile:

```powershell
cd D:\FinOpsFlow
.\venv\Scripts\Activate.ps1
cd finopsflow_dbt
dbt debug
dbt build
```

The `dbt build` command runs the models and their associated data tests.

## Current Project Status

- Cloud billing data normalization audit completed.
- dbt transformation models implemented.
- Automated data tests passed.
- Data reconciliation completed.
- ClickHouse monthly aggregation projection implemented and benchmarked.
- Technical documentation and mid-review presentation prepared.

## Author

**Patnam Pramod Kumar**

B.Tech – Data Science / Computer Science

Annamacharya Institute of Technology & Sciences
