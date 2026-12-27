SELECT
    event_id,
    user_id,
    CAST(event_timestamp AS TIMESTAMP) AS event_timestamp,
    event_type,
    CAST(usage_points AS INTEGER) AS usage_points,
    CAST(event_date AS DATE) AS event_date
FROM {{ source('finopsflow', 'saas_activity_events') }}
