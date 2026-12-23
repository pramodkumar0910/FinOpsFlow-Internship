
SELECT
    service_category,
    provider,
    source_dataset,

    COUNT(*) AS total_records,

    SUM(billed_cost) AS total_billed_cost,

    SUM(effective_cost) AS total_effective_cost

FROM {{ ref('int_cloud_costs') }}

GROUP BY
    service_category,
    provider,
    source_dataset
