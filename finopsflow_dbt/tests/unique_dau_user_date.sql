SELECT
    user_id,
    activity_date,
    COUNT(*) AS record_count
FROM {{ ref('stg_dau_user_activity') }}
GROUP BY
    user_id,
    activity_date
HAVING COUNT(*) > 1