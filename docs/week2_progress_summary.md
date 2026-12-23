# FinOpsFlow - Week 2 Progress Summary

**Reporting date:** December 23, 2026  
**Project:** FinOpsFlow - Cloud Cost Analytics and Optimization

## 1. Overview

During Week 2, work focused on cloud billing data normalization, cross-cloud reconciliation, analytical database benchmarking, dbt transformations, and data quality validation.

The project currently integrates normalized AWS and Azure billing datasets using DuckDB and dbt. ClickHouse was also installed and benchmarked using a separate synthetic dataset.

## 2. Normalization Audit

### AWS EC2
- Reconciled 11,309 source records with 11,309 normalized records.
- All 11,309 tested cost values matched.
- No cost mismatches were found.
- ResourceId, billing currency, charge-period dates, and other tested attributes were verified.

### Azure VM
- Reconciled 3,428 source records with 3,428 normalized records.
- All 3,428 tested cost values matched.
- No cost mismatches were found.
- Tested resource identifiers, currency, charge-period dates, and pricing attributes.

### Azure ResourceId Classification
- Audited 135,271 records with reference classifications.
- All 135,271 normalized classifications matched.
- No mismatches or unmapped records were found.
- Investigated 1,341 Virtual Machine product records classified as AI and Machine Learning based on their Azure ResourceId reference.

### Cross-Cloud Schema
- Compared AWS EC2 and Azure Amortized normalized datasets.
- Both contained the same 34 columns in the same order.
- All corresponding data types matched.
- This establishes consistency for the selected common schema subset, not full FOCUS 1.0 compliance.

## 3. DuckDB and ClickHouse Benchmark

### Benchmark setup
- Created an equivalent 10-million-row synthetic cloud-cost dataset for both engines.
- Included AWS, Azure, and Google Cloud records.
- Stored the ClickHouse database files on the D: drive.
- Installed ClickHouse natively in Ubuntu WSL2 because hardware virtualization was unavailable for the planned Docker setup.

### Average query execution times

| Query | DuckDB | ClickHouse |
|---|---:|---:|
| Monthly cost aggregation | 0.1683 s | 1.093 s |
| Provider cost aggregation | 0.0482 s | 0.992 s |

### Validation
- Both engines processed 10,000,000 records.
- Both returned a grand total effective cost of 49,999,950,000.
- Provider distributions and date ranges matched.
- Monthly and provider aggregation results matched.

### Benchmark limitations
- The benchmark dataset is synthetic, not actual cloud billing data.
- DuckDB ran on Windows, while ClickHouse ran under Ubuntu WSL2.
- The benchmark is preliminary because the execution environments were not identical.
- The monthly ClickHouse aggregation did not meet the one-second target in the measured runs.
- The provider aggregation averaged 0.992 seconds.

### ClickHouse Monthly Aggregation Optimization

The original ClickHouse monthly aggregation averaged 1.093 seconds, exceeding the target of less than one second.

To improve performance, a monthly aggregation projection named `monthly_costs_projection` was added to the `finopsflow_benchmark.cloud_costs` table.

The projection pre-aggregates EffectiveCost by month using `ChargePeriodStart`.

#### Projection validation

- Materialized the projection.
- Used ClickHouse EXPLAIN to verify that the query execution plan selected the projection.
- Developed `scripts/benchmark_projection.py` to compare execution with and without the projection.
- Performed three warm-up runs and 20 measured runs per mode (40 measured executions).
- Alternated execution order between the two modes.
- Recorded results in `results/projection_benchmark.csv`.

#### Benchmark results

| Metric | Without Projection | With Projection |
|---|---:|---:|
| Measured runs | 20 | 20 |
| Average execution time | 0.7817 s | 0.2183 s |
| Median execution time | 0.7670 s | 0.2019 s |
| Minimum execution time | 0.6656 s | 0.1833 s |
| Maximum execution time | 1.1173 s | 0.3195 s |
| Standard deviation | 0.1010 s | 0.0373 s |

#### Observed improvement

- Median execution time reduction: 73.67%.
- Median speedup: approximately 3.80×.
- Projection-enabled average: 0.2183 seconds.
- All 20 projection-enabled executions completed below one second.

The projection-enabled monthly aggregation achieved the under-one-second target in all measured runs. These are local ClickHouse client-observed timings, including client startup and connection overhead.

The original DuckDB versus ClickHouse benchmark remains unchanged. The projection experiment is a separate optimization experiment and does not replace the original benchmark.


#### New implementation files

- `scripts/benchmark_projection.py`
- `results/projection_benchmark.csv`

The results provide evidence that ClickHouse projections can significantly improve the tested monthly aggregation workload.

## 4. dbt Transformation Pipeline

Implemented seven dbt SQL models:

| Layer | Models |
|---|---|
| Staging | stg_aws_billing, stg_azure_actual, stg_azure_amortized |
| Intermediate | int_cloud_costs |
| Marts | account_cost_aggregation, daily_cost_aggregation, service_category_cost_aggregation |

The intermediate model combines AWS, Azure Actual, and Azure Amortized data using UNION ALL.

BilledCost and EffectiveCost are kept separate. Azure Actual and Azure Amortized remain identifiable through the source_dataset field.

## 5. Data Quality and Reconciliation

The December 23 dbt build completed with:

| Result | Count |
|---|---:|
| Models built | 7 |
| Tests passed | 6 |
| Warnings | 0 |
| Errors | 0 |
| Skipped | 0 |
| Total build operations | 13 |

### Source-to-intermediate reconciliation

| Dataset | Source records | Intermediate records |
|---|---:|---:|
| AWS | 10,000 | 10,000 |
| Azure Actual | 135,253 | 135,253 |
| Azure Amortized | 135,271 | 135,271 |
| **Total** | **280,524** | **280,524** |

Relevant source cost totals reconciled successfully.

### Mart validation
- All three marts reconciled with the intermediate model.
- Record-count differences were zero.
- Cost differences were zero at 10 decimal places.
- Duplicate aggregation-key groups were zero in all three marts.

## 6. Documentation Completed

The following documentation files are available:

- docs/aws_focus_mapping.md
- docs/azure_cost_analysis.md
- docs/normalization_audit.md
- docs/dbt_transformation_pipeline.md
- docs/benchmark/duckdb_vs_clickhouse.md
- `docs/FinOpsFlow_Technical_Report.md`
## 7. Remaining Mid-Project Review Work

The following items still need attention:

1. Prepare the Mid-Project Review PowerPoint presentation.
2. Prepare technical viva questions and answers.
3. Review and update the main README with the latest implementation details.
4. Organize benchmark evidence and screenshots if required.
5. Confirm whether the internship specifically requires Docker or accepts native ClickHouse installation.
6. Perform a final GitHub repository and documentation review.

## 8. Overall Progress

Week 2 established the normalization audit evidence, a working dbt transformation pipeline, successful data quality tests, and a preliminary DuckDB versus ClickHouse benchmark.

The results demonstrate successful reconciliation for the audited datasets and consistent analytical outputs across the tested database engines.

The project is progressing toward the Mid-Project Review. Remaining presentation and repository tasks should be completed before treating the review package as final.
