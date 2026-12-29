SELECT
    activity_date AS event_date,
    COUNT(DISTINCT user_id) AS daily_active_users,
    COUNT(*) AS total_active_user_records
FROM {{ ref('stg_dau_user_activity') }}
GROUP BY activity_date