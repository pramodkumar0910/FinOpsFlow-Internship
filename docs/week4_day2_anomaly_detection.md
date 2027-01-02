# Week 4 – Day 2: Anomaly Detection

## 1. Objective

Implement an Isolation Forest-based anomaly detection system to identify unusual daily cloud resource spending patterns in FinOpsFlow.

## 2. Tools and Technologies

- Python 3.12
- Pandas
- NumPy
- Scikit-learn
- Isolation Forest
- DuckDB
- Parquet

## 3. Implementation

### Data preparation
- Loaded the resource-level daily cost dataset generated on Day 1.
- Used resource ID, billing date, daily effective cost, and billing record count.
- Filtered positive spending records with identifiable resource IDs.
- Calculated historical median spending using previous positive-cost observations.
- Generated cost-to-historical-median ratios and logarithmic features.

### Isolation Forest model
- Implemented separate provider-level model training.
- Used Isolation Forest with 100 estimators.
- Set contamination to 0.02.
- Used a fixed random state of 42 for reproducibility.
- Generated anomaly predictions and anomaly scores.
- Classified records as `NORMAL`, `POTENTIAL_ANOMALY`, `INSUFFICIENT_HISTORY`, or `INSUFFICIENT_DATA`.

## 4. Detection Results

| Metric | Result |
|---|---:|
| Source resource-day records | 80,617 |
| Identifiable positive-spend records | 13,470 |
| Azure eligible records | 10,574 |
| Azure potential anomalies | 212 |
| Azure normal records | 10,362 |
| Azure insufficient-history records | 2,096 |
| AWS eligible records | 8 |
| AWS model status | Insufficient data |

The Azure model successfully generated 212 potential anomaly records. AWS model training was skipped because only eight records had sufficient historical baselines, below the minimum of ten.

## 5. Anomaly Results Storage

The generated anomaly results were saved to:

`data/processed/resource_cost_anomalies.parquet`

The output includes resource identifiers, billing dates, daily effective costs, historical median costs, anomaly predictions, detection statuses, and anomaly scores.

## 6. Controlled Anomaly Testing

A separate test script was created:

`tests/test_controlled_anomalies.py`

A controlled dataset was generated with:
- 100 normal spending observations around $100.
- One deliberately introduced abnormal spending value of $500.

The Isolation Forest model correctly identified the $500 observation as a potential anomaly.

**Test result:** PASSED

```text
DailyCost  LogDailyCost  Prediction   DetectionStatus
500.0      6.216606      -1           POTENTIAL_ANOMALY

SUCCESS: Controlled spending spike detected!
```

## 7. Conclusion

The Day 2 anomaly detection implementation and controlled testing were completed successfully.

FinOpsFlow can now generate resource-level potential anomaly predictions and save the results for further use.

The AWS data limitation and the unsupervised nature of Isolation Forest mean that detected anomalies should be treated as candidates for investigation, not confirmed cost incidents.