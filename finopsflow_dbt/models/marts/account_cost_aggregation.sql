
SELECT
    account_id,
    provider,
    source_dataset,

    COUNT(*) AS total_records,

    SUM(billed_cost) AS total_billed_cost,

    SUM(effective_cost) AS total_effective_cost

FROM {{ ref('int_cloud_costs') }}

GROUP BY
    account_id,
    provider,
    source_dataset
