SELECT
    user_id,
    CAST(signup_date AS DATE) AS signup_date,
    country,
    CAST(created_at AS TIMESTAMP) AS created_at
FROM {{ source('finopsflow', 'saas_users') }}
