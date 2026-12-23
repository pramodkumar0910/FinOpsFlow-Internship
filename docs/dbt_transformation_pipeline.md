# FinOpsFlow - dbt Transformation Pipeline

## 1. Objective

The dbt transformation layer organizes normalized AWS and Azure billing data into a unified analytical structure using DuckDB.

It provides staging, intermediate transformation, and aggregation models for cloud cost analysis.

## 2. Data Sources

The dbt project reads three existing tables from the DuckDB `main` schema:

| Source | Description |
|---|---|
| aws_billing | Normalized AWS billing data |
| azure_actual | Normalized Azure actual cost data |
| azure_amortized | Normalized Azure amortized cost data |

These tables are declared in `models/sources.yml`.

## 3. Model Architecture

The pipeline contains seven SQL models.

### Staging Layer

| Model | Source |
|---|---|
| stg_aws_billing | aws_billing |
| stg_azure_actual | azure_actual |
| stg_azure_amortized | azure_amortized |

The staging models select all columns from their respective declared sources without applying additional transformations.

### Intermediate Layer

Model: `int_cloud_costs`

This model combines the three staging models using `UNION ALL`.

The common output fields are:

- provider
- account_id
- service_category
- cost_date
- billed_cost
- effective_cost
- source_dataset

The source-specific cost handling is:

| Source dataset | billed_cost | effective_cost |
|---|---|---|
| AWS | Source BilledCost | Source EffectiveCost |
| Azure Actual | Source BilledCost | NULL |
| Azure Amortized | NULL | Source EffectiveCost |

The model casts the common fields to consistent data types.

`source_dataset` identifies the origin of each record.

### Marts Layer

Three aggregation models are built from `int_cloud_costs`.

| Model | Grouping dimensions |
|---|---|
| account_cost_aggregation | account_id, provider, source_dataset |
| daily_cost_aggregation | cost_date, provider, source_dataset |
| service_category_cost_aggregation | service_category, provider, source_dataset |

Each mart calculates:

- total_records using COUNT(*)
- total_billed_cost using SUM(billed_cost)
- total_effective_cost using SUM(effective_cost)

## 4. Data Quality Tests

Tests are defined in `models/schema.yml`.

| Model | Column | Test |
|---|---|---|
| int_cloud_costs | provider | not_null |
| int_cloud_costs | source_dataset | not_null |
| int_cloud_costs | source_dataset | accepted_values |
| account_cost_aggregation | total_records | not_null |
| daily_cost_aggregation | total_records | not_null |
| service_category_cost_aggregation | total_records | not_null |

Accepted source_dataset values:

- AWS
- Azure Actual
- Azure Amortized

## 5. Validation Results - December 23, 2026

The latest dbt build completed successfully.

| Validation | Result |
|---|---:|
| Models built | 7 |
| Data tests passed | 6 |
| Warnings | 0 |
| Errors | 0 |
| Skipped | 0 |
| Total dbt build operations | 13 |

Total records in `int_cloud_costs`: 280,524.

### Source-to-Intermediate Reconciliation

| Source | Source records | Intermediate records | Cost reconciliation |
|---|---:|---:|---|
| AWS | 10,000 | 10,000 | Billed and effective costs matched |
| Azure Actual | 135,253 | 135,253 | Billed cost matched |
| Azure Amortized | 135,271 | 135,271 | Effective cost matched |
| **Total** | **280,524** | **280,524** | **Matched** |

The cost fields that are intentionally NULL for each Azure dataset are not treated as reconciliation failures.

### Intermediate-to-Mart Reconciliation

All three marts reconciled against the intermediate model:

- Record-count differences: zero.
- Billed-cost and effective-cost differences: zero at 10 decimal places.
- Duplicate aggregation-key groups: zero in all three marts.

## 6. Important Design Decisions

1. AWS, Azure Actual, and Azure Amortized remain identifiable through `source_dataset`.
2. Billed and effective costs are kept as separate measures.
3. Azure Actual and Azure Amortized are not added together.
4. `UNION ALL` preserves source records.
5. Aggregations retain provider and source dataset as grouping dimensions.
6. The dbt models use the existing normalized DuckDB tables as their sources.

## 7. Limitations

- The current staging models use `SELECT *`; they do not perform additional column-level cleaning.
- The intermediate model exposes a common analytical subset of fields rather than every original billing attribute.
- The current tests cover selected nullability and accepted-value rules, not every possible data-quality condition.
- The successful dbt build does not independently establish complete FOCUS 1.0 compliance.

## 8. Conclusion

The dbt transformation pipeline successfully integrates normalized AWS and Azure billing data into a unified analytical model.

The three marts provide account-level, daily, and service-category cost aggregations. The December 23 validation confirmed successful model execution, passing data tests, source reconciliation, and aggregation consistency.
