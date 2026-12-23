# FinOpsFlow - Technical Report

**Project:** FinOpsFlow - Cloud Cost Analytics and Optimization  
**Report:** Mid-Project Technical Report  
**Reporting date:** December 23, 2026

## 1. Executive Summary

FinOpsFlow is a cloud cost analytics project designed to organize billing data from multiple cloud providers into a consistent analytical structure.

The current implementation focuses on AWS and Microsoft Azure billing datasets. It uses DuckDB for analytical storage and transformation, dbt for SQL-based modeling, and ClickHouse for a separate large-scale performance benchmark.

The work completed includes billing data normalization, source-to-normalized reconciliation, Azure ResourceId classification validation, cross-cloud schema comparison, dbt model development, data quality testing, and a preliminary database benchmark.

## 2. Project Objectives

1. Ingest and organize cloud billing datasets.
2. Normalize selected AWS and Azure billing fields.
3. preserve source-specific billing information and cost semantics.
4. Validate normalized records against their source datasets.
5. Build a unified analytical model using dbt and DuckDB.
6. Create account-level, daily, and service-category cost aggregations.
7. Evaluate DuckDB and ClickHouse using equivalent synthetic benchmark data.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Data processing and analysis |
| pandas | Dataset inspection and processing |
| DuckDB | Analytical database |
| dbt Core | SQL transformation and data testing |
| dbt-duckdb | DuckDB adapter for dbt |
| ClickHouse 26.8 | Separate analytical database benchmark |
| Ubuntu WSL2 | Native ClickHouse environment |
| Git and GitHub | Version control and project hosting |

Docker was not used for ClickHouse because hardware virtualization was unavailable in the development environment. ClickHouse was installed natively in Ubuntu WSL2 instead.

## 4. Source Datasets

### AWS

The project includes a synthetic AWS CUR-style billing dataset.

- 10,000 records in the documented AWS mapping dataset.
- Currency: USD.
- Usage line items are present.
- Selected AWS fields are mapped to common billing fields.

The separate AWS EC2 reconciliation examined 11,309 source records.

### Microsoft Azure

Two cost datasets are maintained separately:

| Dataset | Records |
|---|---:|
| Actual Cost | 135,253 |
| Amortized Cost | 135,271 |

Actual and Amortized Cost represent different billing views. They are not added together.

Negative costs are preserved because they can represent legitimate adjustments or credits.

## 5. Normalization Methodology

The normalization process maps source-specific billing fields into a common analytical structure while preserving important source semantics.

### AWS mapping

Examples of the documented mappings include:

| AWS source field | Normalized field |
|---|---|
| lineItem/UsageAccountId | BillingAccountId |
| lineItem/UnblendedCost | BilledCost |
| lineItem/UnblendedCost | EffectiveCost |
| lineItem/CurrencyCode | BillingCurrency |
| lineItem/UsageStartDate | ChargePeriodStart |
| lineItem/UsageEndDate | ChargePeriodEnd |
| product/ProductName | ServiceName |
| lineItem/ProductCode | ServiceCategory |

The EffectiveCost mapping is provisional for the synthetic AWS dataset. It should not be interpreted as proof of production AWS CUR or complete FOCUS compatibility.

### Azure mapping and classification

Azure Actual and Amortized datasets are retained separately.

The Amortized source's `CostInBillingCurrency` maps to `EffectiveCost`.

`EffectivePrice` is a unit price and is not substituted for total cost.

Azure service classification uses ResourceId reference information where available.

### Special VM classification finding

A targeted audit examined 1,341 records for:

`Virtual Machines Dv2/DSv2 Series - D11 v2/DS11 v2 - US East 2`

All 1,341 were classified as `AI and Machine Learning` based on their matching ResourceId reference.

Although the billing meter metadata describes Virtual Machines and the Compute service family, the reference identifies the underlying service as Azure Machine Learning.

The ResourceId-based classification was retained rather than being overwritten using meter metadata alone.

## 6. Normalization Audit Results

### AWS EC2

| Validation | Result |
|---|---:|
| Source records | 11,309 |
| Normalized records | 11,309 |
| Cost matches | 11,309 |
| Cost mismatches | 0 |
| Maximum absolute cost difference | 0.0 |

The source and normalized EffectiveCost totals were both 391.3732937716.

### Azure VM

| Validation | Result |
|---|---:|
| Source records | 3,428 |
| Normalized records | 3,428 |
| Cost matches | 3,428 |
| Cost mismatches | 0 |

The source and normalized EffectiveCost totals were both 2,084.7339832958023.

### Azure ResourceId classification

| Validation | Result |
|---|---:|
| Reference-classified records | 135,271 |
| Matching normalized classifications | 135,271 |
| Mismatches | 0 |
| Unmapped records | 0 |

All audited ResourceId-based classifications were preserved.

### Cross-cloud schema

AWS EC2 and Azure Amortized normalized datasets both contained the same 34 columns in the same order, with matching data types.

This confirms consistency for the selected common schema subset. It does not establish complete FOCUS 1.0 conformance.

## 7. Database Architecture

### DuckDB

DuckDB is used as the main analytical database for the current billing data and dbt models.

The production database is:

`data/processed/finopsflow.duckdb`

A separate benchmark database was used for DuckDB performance measurements.

### ClickHouse

ClickHouse was installed natively in Ubuntu WSL2.

Its data directory is configured on the Windows D: drive through:

`/mnt/d/FinOpsFlow/clickhouse_data/`

A separate database named `finopsflow_benchmark` was created.

The benchmark table uses the MergeTree engine, monthly date partitioning, and an ordering key based on ChargePeriodStart and Provider.

## 8. dbt Transformation Architecture

The dbt project contains seven SQL models.

### Staging models

- `stg_aws_billing`
- `stg_azure_actual`
- `stg_azure_amortized`

These models select data from the existing DuckDB source tables.

### Intermediate model

`int_cloud_costs` combines the staging models using `UNION ALL`.

The common output fields are:

- provider
- account_id
- service_category
- cost_date
- billed_cost
- effective_cost
- source_dataset

The model preserves source identity and keeps billed and effective costs separate.

Azure Actual has an effective cost of NULL in this intermediate model, while Azure Amortized has a billed cost of NULL. These are intentional design choices based on the current mappings.

### Mart models

| Model | Aggregation |
|---|---|
| account_cost_aggregation | Account, provider, source dataset |
| daily_cost_aggregation | Date, provider, source dataset |
| service_category_cost_aggregation | Service category, provider, source dataset |

Each mart calculates record counts, total billed cost, and total effective cost.

## 9. dbt Testing and Reconciliation

The December 23 dbt build completed successfully.

| Result | Count |
|---|---:|
| Models built | 7 |
| Tests passed | 6 |
| Warnings | 0 |
| Errors | 0 |
| Skipped | 0 |
| Total build operations | 13 |

The intermediate model contained 280,524 records.

### Source reconciliation

| Source | Source records | Intermediate records |
|---|---:|---:|
| AWS | 10,000 | 10,000 |
| Azure Actual | 135,253 | 135,253 |
| Azure Amortized | 135,271 | 135,271 |
| **Total** | **280,524** | **280,524** |

Relevant cost totals reconciled successfully against the original source tables.

### Mart reconciliation

- All three marts reconciled with the intermediate model.
- Record-count differences were zero.
- Cost differences were zero at 10 decimal places.
- Duplicate aggregation-key groups were zero in all three marts.

## 10. DuckDB vs ClickHouse Benchmark

The benchmark used 10 million synthetic cloud-cost records with AWS, Azure, and Google Cloud providers.

Both databases returned matching aggregation results.

### Average query execution time

| Query | DuckDB | ClickHouse |
|---|---:|---:|
| Monthly cost aggregation | 0.1683 seconds | 1.093 seconds |
| Provider cost aggregation | 0.0482 seconds | 0.992 seconds |

The monthly aggregation calculates the sum of EffectiveCost grouped by month.

The provider aggregation calculates record count, total effective cost, and average effective cost for each provider.

### Benchmark validation

| Validation | Result |
|---|---:|
| Records | 10,000,000 |
| Grand total effective cost | 49,999,950,000 |
| First date | 2025-01-01 |
| Last date | 2025-12-31 |

Both engines returned matching monthly and provider-level aggregation results.

### Benchmark limitations

- The benchmark dataset is synthetic.
- DuckDB ran on Windows, while ClickHouse ran under Ubuntu WSL2.
- The operating systems and client environments were not identical.
- Only two aggregation workloads were evaluated.
- ClickHouse's monthly aggregation averaged 1.093 seconds, exceeding the one-second target.

Therefore, these measurements are preliminary and do not establish that one database is universally faster.

### Monthly Aggregation Optimization Using ClickHouse Projection

The original ClickHouse monthly aggregation benchmark recorded an average execution time of 1.093 seconds, exceeding the target of less than one second.

To improve query performance, a monthly aggregation projection was introduced on the `finopsflow_benchmark.cloud_costs` table.

**Projection name:** `monthly_costs_projection`

The projection stores pre-aggregated monthly EffectiveCost values grouped by the month derived from `ChargePeriodStart`.

```sql
ALTER TABLE finopsflow_benchmark.cloud_costs
ADD PROJECTION monthly_costs_projection
(
    SELECT
        toStartOfMonth(ChargePeriodStart) AS month,
        sum(EffectiveCost)
    GROUP BY month
);
```

The projection was materialized, and its utilization was verified using ClickHouse `EXPLAIN`. The execution plan confirmed that ClickHouse selected the projection for the monthly aggregation query.

#### Projection benchmark methodology

A Python benchmarking script, `scripts/benchmark_projection.py`, was developed to compare monthly aggregation query execution with and without the projection.

- Three warm-up runs were performed for each mode.
- Twenty measured runs were performed per mode, resulting in 40 measured executions.
- Execution order was alternated between the two modes to reduce systematic ordering bias.
- Execution times were recorded in `results/projection_benchmark.csv`.
- Measurements include local ClickHouse client startup and connection overhead.

#### Projection benchmark results

| Metric | Without Projection | With Projection |
|---|---:|---:|
| Number of measured runs | 20 | 20 |
| Average execution time | 0.7817 seconds | 0.2183 seconds |
| Median execution time | 0.7670 seconds | 0.2019 seconds |
| Minimum execution time | 0.6656 seconds | 0.1833 seconds |
| Maximum execution time | 1.1173 seconds | 0.3195 seconds |
| Standard deviation | 0.1010 seconds | 0.0373 seconds |

**Observed performance improvement:**

- Median execution time reduction: 73.67%.
- Median speedup: approximately 3.80×.
- Projection-enabled average execution time: 0.2183 seconds.
- All 20 projection-enabled measured executions completed below one second.

The projection-enabled monthly aggregation achieved the target of less than one second in all measured runs.

These results represent local client-observed execution times, including client startup and connection overhead. They demonstrate the improvement under the tested environment and workload; they should not be interpreted as a universal performance guarantee.


## 11. Known Limitations

1. The AWS CUR-style mapping dataset is synthetic.
2. The normalization audit covers selected records and fields rather than every possible billing attribute.
3. The common 34-column schema comparison does not prove complete FOCUS 1.0 compliance.
4. Docker-based ClickHouse installation was not completed.
5. The ClickHouse benchmark uses synthetic rather than production billing records.
6. Database benchmark environments were not fully controlled.
7. The current dbt staging models use `SELECT *` and do not apply additional column-level cleaning.
8. The six dbt tests cover selected quality rules rather than every possible data-quality condition.

## 12. Future Improvements

- Expand normalization coverage across additional cloud billing fields.
- Add more comprehensive data quality tests.
- Introduce incremental dbt models where appropriate.
- Evaluate additional cost optimization metrics.
- Benchmark more complex analytical queries.
- Compare both databases under identical operating-system and hardware conditions.
- Improve documentation and dashboard integration.
- Review full FOCUS specification compliance separately.

## 13. Conclusion

FinOpsFlow has established a working cloud billing normalization and analytical transformation workflow for the selected AWS and Azure datasets.

The normalization audits demonstrated successful reconciliation for the tested records and attributes. The dbt pipeline successfully built seven models and passed all six configured tests. The DuckDB and ClickHouse benchmark processed equivalent 10-million-row synthetic datasets and returned matching analytical results.

The current results provide a technical foundation for the Mid-Project Review. Further work is required to expand data coverage, improve benchmarking controls, and complete the remaining presentation and repository deliverables.
