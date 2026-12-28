SELECT
    event_date,
    COUNT(DISTINCT user_id) AS daily_active_users,
    COUNT(*) AS total_events
FROM {{ source('finopsflow', 'dau_activity_events') }}
GROUP BY event_date