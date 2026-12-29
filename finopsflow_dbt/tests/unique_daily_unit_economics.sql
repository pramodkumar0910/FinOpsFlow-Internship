SELECT
    provider,
    cost_date,
    COUNT(*) AS record_count
FROM {{ ref('daily_unit_economics') }}
GROUP BY
    provider,
    cost_date
HAVING COUNT(*) > 1