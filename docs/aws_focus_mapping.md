# AWS to FOCUS-Style Mapping Documentation

## 1. Source Dataset

- Source: Synthetic AWS CUR-style billing dataset
- Records: 10,000
- Line item type: Usage only
- Currency: USD

## 2. Field Mapping

| Source AWS Field | Normalized Field | Mapping |
|---|---|---|
| lineItem/UsageAccountId | BillingAccountId | Direct |
| lineItem/UnblendedCost | BilledCost | Direct |
| lineItem/UnblendedCost | EffectiveCost | Provisional direct mapping |
| lineItem/CurrencyCode | BillingCurrency | Direct |
| bill/BillingPeriodStartDate | BillingPeriodStart | Direct |
| bill/BillingPeriodEndDate | BillingPeriodEnd | Direct |
| lineItem/UsageStartDate | ChargePeriodStart | Direct |
| lineItem/UsageEndDate | ChargePeriodEnd | Direct |
| product/ProductName | ServiceName | Direct |
| lineItem/ProductCode | ServiceCategory | Mapping dictionary |
| lineItem/LineItemType | ChargeCategory | Mapping dictionary |
| lineItem/UsageAmount | PricingQuantity | Direct |
| product/region | RegionId | Direct |

## 3. Validation Results

- Total records: 10,000
- PricingQuantity matches source: True
- ServiceCategory mapping matches: True
- ChargeCategory mapping matches: True
- EffectiveCost matches source: True
- Unmapped ServiceCategory records: 0
- Unmapped ChargeCategory records: 0

### Cost Calculation Verification

- Formula checked: UnblendedRate × UsageAmount
- Compared against: UnblendedCost
- Records tested: 10,000
- Records within tolerance (0.000001): 10,000
- Records outside tolerance: 0
- Maximum observed difference: 0.0000005
- Result: All records match within the specified rounding tolerance.
## 4. Known Limitations

- The dataset is synthetic, not production AWS CUR data.
- Only Usage line items are present.
- EffectiveCost is provisionally mapped from UnblendedCost for this dataset.
- PricingUnit is unavailable in the current source mapping and remains null.
- ResourceId and ResourceName are unavailable and remain null.
- These mappings do not establish complete FOCUS 1.0 compliance.