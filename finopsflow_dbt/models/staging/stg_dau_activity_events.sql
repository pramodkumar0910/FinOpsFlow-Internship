WITH source_data AS (
    SELECT
        TRIM(CAST(event_id AS VARCHAR)) AS event_id,
        TRIM(CAST(user_id AS VARCHAR)) AS user_id,
        CAST(event_timestamp AS TIMESTAMP) AS event_timestamp,
        LOWER(TRIM(CAST(event_type AS VARCHAR))) AS event_type,
        CAST(usage_points AS INTEGER) AS usage_points,
        CAST(event_date AS DATE) AS event_date
    FROM {{ source('finopsflow', 'dau_activity_events') }}
)

SELECT
    event_id,
    user_id,
    event_timestamp,
    event_type,
    usage_points,
    event_date
FROM source_data
WHERE event_id IS NOT NULL
  AND user_id IS NOT NULL
  AND event_timestamp IS NOT NULL
  AND event_date IS NOT NULL