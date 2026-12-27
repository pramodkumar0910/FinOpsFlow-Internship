SELECT
    subscription_id,
    user_id,
    plan_id,
    CAST(start_date AS DATE) AS start_date,
    CAST(end_date AS DATE) AS end_date,
    status
FROM {{ source('finopsflow', 'saas_subscriptions') }}
