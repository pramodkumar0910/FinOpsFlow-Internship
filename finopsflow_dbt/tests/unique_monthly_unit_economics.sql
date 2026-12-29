SELECT
    provider,
    cost_month,
    COUNT(*) AS record_count
FROM {{ ref('monthly_unit_economics') }}
GROUP BY
    provider,
    cost_month
HAVING COUNT(*) > 1