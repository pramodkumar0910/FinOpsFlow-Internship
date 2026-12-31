# Week 4 - Day 1: Resource-Level Cost Preparation

**Date:** 31 December 2026  
**Project:** FinOpsFlow

## Objective

Prepare a standardized daily resource-level cloud cost dataset for
the upcoming anomaly detection implementation.

## 1. Source datasets

### AWS

- Source: `data/raw/focus/focus_sample_100000.csv`
- Provider filter: AWS
- Cost field: `EffectiveCost`
- Resource identifier: `ResourceId`
- Billing date: Date portion of `ChargePeriodStart`
- Records: 94,351

### Azure

- Source table: `azure_amortized`
- Cost field: `EffectiveCost`
- Resource identifier: `ResourceId`
- Billing date: Date portion of `ChargePeriodStart`
- Records: 135,271

## 2. Aggregation implementation

Created `src/prepare_resource_daily_costs.py`.

The script groups billing records by provider, resource ID and
billing date. It calculates:

- Daily effective cost using SUM(EffectiveCost).
- Billing record count using COUNT(*).
- Unique resource counts for validation.

AWS and Azure data are combined into the DuckDB table
`resource_daily_costs`.

The resulting dataset is also exported to:

`data/processed/resource_daily_costs.parquet`

Negative effective costs are preserved to retain billing
adjustments and credits in the net cost calculations.

## 3. Validation results

| Metric | AWS | Azure |
|---|---:|---:|
| Source records | 94,351 | 135,271 |
| Identified records | 94,351 | 135,271 |
| Unique resources | 43,745 | 724 |
| Resource-day records | 67,565 | 13,052 |
| Source cost | $304.32 | $36,040.60 |
| Aggregated cost | $304.32 | $36,040.60 |
| Difference | $0.00 | $0.00 |

Both provider aggregations reconcile with their respective
source datasets.

## 4. Important observations

- AWS FOCUS data and Azure Amortized data cover different
  billing periods.
- AWS FOCUS is a sample dataset and is separate from the
  synthetic AWS CUR data in the `aws_billing` table.
- Azure negative effective costs are retained.
- Provider timelines must remain separate in subsequent
  anomaly analysis.

## 5. Final deliverables

- `src/prepare_resource_daily_costs.py`
- DuckDB table: `resource_daily_costs`
- `data/processed/resource_daily_costs.parquet`
- `docs/week4_day1_resource_cost_preparation.md`

## 6. Outcome

Successfully prepared 80,617 resource-day records across
AWS and Azure.

The resource-level daily cost aggregation was successfully
executed and validated against source billing totals.

This dataset provides the foundation for Week 4 Day 2:
Isolation Forest-based cloud cost anomaly detection.
