SELECT
    plan_id,
    plan_name,
    CAST(monthly_price AS DECIMAL(10, 2)) AS monthly_price,
    billing_period
FROM {{ source('finopsflow', 'saas_plans') }}
