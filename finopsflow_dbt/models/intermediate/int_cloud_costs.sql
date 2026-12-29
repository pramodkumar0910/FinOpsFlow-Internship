-- Combine AWS and Azure billing data
-- while keeping BilledCost and EffectiveCost separate.

SELECT
    CAST(Provider AS VARCHAR) AS provider,
    CAST(BillingAccountId AS VARCHAR) AS account_id,
    CAST(ServiceCategory AS VARCHAR) AS service_category,
    CAST(ChargePeriodStart AS DATE) AS cost_date,
    CAST(BilledCost AS DOUBLE) AS billed_cost,
    CAST(EffectiveCost AS DOUBLE) AS effective_cost,
    'AWS' AS source_dataset
FROM {{ ref('stg_aws_billing') }}

UNION ALL

SELECT
    CAST(Provider AS VARCHAR) AS provider,
    CAST(BillingAccountId AS VARCHAR) AS account_id,
    CAST(ServiceCategory AS VARCHAR) AS service_category,
    CAST(ChargePeriodStart AS DATE) AS cost_date,
    CAST(BilledCost AS DOUBLE) AS billed_cost,
    CAST(NULL AS DOUBLE) AS effective_cost,
    'Azure Actual' AS source_dataset
FROM {{ ref('stg_azure_actual') }}

UNION ALL

SELECT
    CAST(Provider AS VARCHAR) AS provider,
    CAST(BillingAccountId AS VARCHAR) AS account_id,
    CAST(ServiceCategory AS VARCHAR) AS service_category,
    CAST(ChargePeriodStart AS DATE) AS cost_date,
    CAST(BilledCost AS DOUBLE) AS billed_cost,
    CAST(EffectiveCost AS DOUBLE) AS effective_cost,
    'Azure Amortized' AS source_dataset
FROM {{ ref('stg_azure_amortized') }}