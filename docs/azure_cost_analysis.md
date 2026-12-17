# Azure Cost Analysis

## Dataset Details

| Dataset | Records | Columns |
|---|---:|---:|
| Actual Cost | 135,253 | 55 |
| Amortized Cost | 135,271 | 55 |

## Actual vs Amortized Cost

### Actual Cost
- Total cost: $35,445.86
- Reservation records: 618
- Savings Plan records: 66
- Purchase records: 1
- Usage records: 135,252

### Amortized Cost
- Total cost: $36,040.60
- Reservation records: 617
- Savings Plan records: 85
- UnusedSavingsPlan records: 19
- Usage records: 135,252

## Key Findings

1. OnDemand and Spot costs are identical in both datasets.
2. Reservation costs are distributed differently in the amortized dataset.
3. Savings Plan costs appear in the amortized dataset.
4. The amortized dataset contains 19 UnusedSavingsPlan records.
5. Negative costs are present and must be preserved.
6. Actual and Amortized datasets represent different cost views and must not be added together.

## FinOpsFlow Design Decision

Both datasets will be retained as separate input views.

The original ChargeType and PricingModel values will be preserved during ingestion.

FOCUS ChargeCategory and EffectiveCost mappings will be implemented only after verifying their definitions and source semantics.