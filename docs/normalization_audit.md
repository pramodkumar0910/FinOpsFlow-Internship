# FinOpsFlow - Cloud Billing Normalization Audit

## 1. Objective

This audit evaluates whether selected AWS and Azure billing records were preserved correctly during normalization into the FinOpsFlow common cloud-cost structure.

The audit focuses on record counts, cost reconciliation, important billing attributes, Azure ResourceId-based service classification, and cross-cloud schema consistency.

## 2. AWS EC2 Reconciliation

### Dataset and results

| Validation | Result |
|---|---:|
| Source EC2 records | 11,309 |
| Normalized EC2 records | 11,309 |
| Cost-matching records | 11,309 |
| Cost-mismatching records | 0 |
| Maximum absolute cost difference | 0.0 |
| Source EffectiveCost total | 391.3732937716 |
| Normalized EffectiveCost total | 391.3732937716 |

### Attribute checks

- ResourceId matched for all 11,309 records.
- ChargePeriodStart and ChargePeriodEnd matched.
- BillingCurrency matched.
- PricingQuantity and PricingUnit matched, including missing values.
- BillingPeriodStart and BillingPeriodEnd matched.
- PricingUnit was missing in 750 records in both source and normalized data.
- BilledCost remained NULL because no source mapping was established for this AWS EC2 reconciliation.

**Result:** All 11,309 AWS EC2 records reconciled successfully for the tested fields and cost values.

## 3. Azure VM Reconciliation

### Dataset and results

| Validation | Result |
|---|---:|
| Source VM records | 3,428 |
| Normalized VM records | 3,428 |
| Cost-matching records | 3,428 |
| Cost-mismatching records | 0 |
| Source EffectiveCost total | 2,084.7339832958023 |
| Normalized EffectiveCost total | 2,084.7339832958023 |

### Attribute checks

- ResourceId matched for all 3,428 records.
- BillingCurrency matched for all 3,428 records.
- ChargePeriodStart and ChargePeriodEnd matched for all 3,428 records.
- PricingQuantity matched.
- PricingUnit matched in 3,406 records; 22 records had missing values in both datasets.
- Azure billing-period start and end values matched across all 135,271 amortized records.

**Result:** All tested Azure VM records reconciled without cost mismatches.

## 4. Azure ResourceId Classification Audit

The Azure ResourceId reference data was used to verify service classification preservation.

| Validation | Result |
|---|---:|
| Records with reference classification | 135,271 |
| Matching normalized classifications | 135,271 |
| Classification mismatches | 0 |
| Unmapped records | 0 |
| Classification preservation | 100% |

The normalized service classifications matched the ResourceId reference classifications for all audited records.

## 5. Azure Virtual Machine Classification Finding

A targeted review examined 1,341 records with the following product:

`Virtual Machines Dv2/DSv2 Series - D11 v2/DS11 v2 - US East 2`

All 1,341 records were classified as:

`AI and Machine Learning`

The billing meter metadata describes Virtual Machines and the Compute service family. However, the matching ResourceId reference identifies the service as Azure Machine Learning, with the service category AI and Machine Learning.

**Design decision:** Preserve the ResourceId-based service classification rather than overriding it using the billing meter's product description alone.

This distinction separates the billed meter from the underlying resource service classification.

## 6. Cross-Cloud Schema Comparison

The AWS EC2 and Azure Amortized normalized datasets were compared.

| Validation | Result |
|---|---|
| AWS EC2 shape | 11,309 rows × 34 columns |
| Azure Amortized shape | 135,271 rows × 34 columns |
| Column names | Same |
| Column order | Same |
| Data types | Same |
| AWS-only columns | None |
| Azure-only columns | None |

**Result:** Both datasets use the same 34-column common schema subset, with matching column order and data types.

This comparison demonstrates schema consistency for the selected normalized datasets. It does not establish complete FOCUS 1.0 specification compliance.

## 7. Cost Mapping and Interpretation

- AWS EC2 EffectiveCost reconciled against the source cost values.
- Azure Amortized EffectiveCost maps from the source CostInBillingCurrency field.
- CostInBillingCurrency is a total cost field; EffectivePrice represents a unit price and must not be substituted for total cost.
- Azure Actual and Azure Amortized are separate cost views.
- Negative costs are preserved because they may represent legitimate credits or adjustments.
- BilledCost is not invented where a valid source mapping has not been established.

## 8. Known Limitations

1. The audit covers selected AWS EC2 and Azure VM records and the specified Azure reference classifications, not every possible billing attribute.
2. The cross-cloud comparison covers a 34-column common subset, not the complete FOCUS 1.0 schema.
3. The AWS CUR-style dataset used elsewhere in the project is synthetic and does not establish production AWS CUR compatibility.
4. Some source fields are unavailable or null and are preserved as such rather than populated with unsupported assumptions.
5. Classification accuracy depends on the quality and coverage of the Azure ResourceId reference data.

## 9. Conclusion

The audited AWS EC2 and Azure VM records reconciled successfully for the tested record counts, costs, and billing attributes.

All 135,271 Azure ResourceId classifications matched their normalized classifications. The 1,341-record Azure VM classification finding was retained based on the ResourceId reference evidence.

The AWS EC2 and Azure Amortized datasets also shared an identical 34-column schema subset with matching data types and column order.

These results support the consistency of the audited FinOpsFlow normalization process while keeping the scope of the audit and FOCUS compliance claims explicit.
