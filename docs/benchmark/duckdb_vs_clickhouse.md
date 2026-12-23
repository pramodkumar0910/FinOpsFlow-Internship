# DuckDB vs ClickHouse Performance Benchmark

## 1. Objective

The objective is to compare DuckDB and ClickHouse using equivalent cloud-cost datasets containing 10 million synthetic records.

The benchmark evaluates:
- Monthly cost aggregation.
- Cloud-provider cost aggregation.
- Query execution time.
- Data consistency and validation.

## 2. Dataset Details

| Property | Value |
|---|---|
| Total records | 10,000,000 |
| Providers | AWS, Azure, Google Cloud |
| First date | 2025-01-01 |
| Last date | 2025-12-31 |
| Grand total cost | 49,999,950,000 |
| Data type | Synthetic benchmark data |

Both databases use the same provider distribution, dates and cost-generation logic.

## 3. Provider Distribution

| Provider | Records |
|---|---:|
| AWS | 3,333,334 |
| Azure | 3,333,333 |
| Google Cloud | 3,333,333 |
| **Total** | **10,000,000** |

## 4. Benchmark Queries

### Query 1: Monthly Cost Aggregation

Calculates the total effective cost for each month.

```sql
SELECT
    toStartOfMonth(ChargePeriodStart) AS month,
    sum(EffectiveCost) AS total_effective_cost
FROM cloud_costs
GROUP BY month
ORDER BY month;
```

### Query 2: Provider Cost Aggregation

Calculates record count, total effective cost and average cost for each provider.

```sql
SELECT
    Provider,
    count(*) AS total_records,
    sum(EffectiveCost) AS total_effective_cost,
    avg(EffectiveCost) AS average_cost
FROM cloud_costs
GROUP BY Provider
ORDER BY total_effective_cost DESC;
```

## 5. Performance Results

One warm-up execution and three measured executions were performed for each query.

### 5.1 Average Execution Times

| Query | DuckDB Average | ClickHouse Average |
|---|---:|---:|
| Monthly aggregation | 0.1683 seconds | 1.093 seconds |
| Provider aggregation | 0.0482 seconds | 0.992 seconds |

### 5.2 ClickHouse Individual Timings

| Query | Warm-up | Run 1 | Run 2 | Run 3 | Average |
|---|---:|---:|---:|---:|---:|
| Monthly | 0.891 s | 0.994 s | 1.125 s | 1.161 s | 1.093 s |
| Provider | 1.179 s | 1.103 s | 0.968 s | 0.905 s | 0.992 s |

### 5.3 DuckDB Individual Timings

| Query | Run 1 | Run 2 | Run 3 | Average |
|---|---:|---:|---:|---:|
| Monthly | 0.1989 s | 0.1515 s | 0.1546 s | 0.1683 s |
| Provider | 0.0623 s | 0.0484 s | 0.0338 s | 0.0482 s |

## 6. Data Validation

Both databases returned matching validation results.

| Validation | Result |
|---|---:|
| Total records | 10,000,000 |
| Grand total cost | 49,999,950,000 |
| First date | 2025-01-01 |
| Last date | 2025-12-31 |

Additional validation:
- Provider record counts matched.
- Monthly cost aggregation results matched.
- Provider-level total costs matched.
- Provider-level average costs matched.

## 7. Benchmark Environment and Limitations

- DuckDB was benchmarked on Windows using a persistent Python connection.
- ClickHouse was benchmarked natively in Ubuntu under WSL2 using a persistent interactive client.
- Both databases used equivalent synthetic datasets.
- The operating-system and execution-environment differences mean this is a preliminary comparison, not a fully controlled performance test.
- The benchmark dataset does not represent actual cloud billing records.
- Only two aggregation workloads were evaluated.
- The results should not be treated as proof that one database is universally faster.

## 8. Conclusion

Both DuckDB and ClickHouse successfully processed the 10-million-record synthetic cloud-cost dataset and returned matching analytical results.

DuckDB recorded lower execution times in these particular measurements. However, further testing under identical operating-system and hardware conditions is required before drawing a definitive performance conclusion.

This benchmark demonstrates that FinOpsFlow can use both analytical database engines to process and aggregate large cloud-cost datasets.
