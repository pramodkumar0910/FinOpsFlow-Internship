SELECT DISTINCT
    CAST(TRIM(user_id) AS VARCHAR) AS user_id,
    CAST(event_date AS DATE) AS activity_date
FROM {{ ref('stg_dau_activity_events') }}
WHERE user_id IS NOT NULL
  AND event_date IS NOT NULL