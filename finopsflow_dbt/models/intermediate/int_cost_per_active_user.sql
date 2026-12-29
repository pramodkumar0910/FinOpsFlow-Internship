
-- Calculate shared cloud costs and allocate them equally
-- across active users for each provider and date.

WITH daily_shared_cost AS (
    SELECT
        provider,
        cost_date,
        SUM(effective_cost) AS daily_shared_cost
    FROM {{ ref('int_cloud_costs') }}
    WHERE service_category IN ('Compute', 'Databases')
      AND source_dataset IN ('AWS', 'Azure Amortized')
      AND effective_cost IS NOT NULL
    GROUP BY
        provider,
        cost_date
),

daily_cost_with_dau AS (
    SELECT
        c.provider,
        c.cost_date,
        c.daily_shared_cost,
        COALESCE(d.daily_active_users, 0) AS daily_active_users
    FROM daily_shared_cost c
    LEFT JOIN {{ ref('int_daily_active_users') }} d
        ON c.cost_date = d.event_date
),

user_level_allocation AS (
    SELECT
        c.provider,
        c.cost_date,
        u.user_id,
        c.daily_shared_cost,
        c.daily_active_users,

        CASE
            WHEN c.daily_active_users > 0
            THEN c.daily_shared_cost / c.daily_active_users
            ELSE NULL
        END AS cost_per_active_user

    FROM daily_cost_with_dau c
    LEFT JOIN {{ ref('stg_dau_user_activity') }} u
        ON c.cost_date = u.activity_date
)

SELECT
    provider,
    cost_date,
    user_id,
    daily_shared_cost,
    daily_active_users,
    cost_per_active_user,

    CASE
        WHEN daily_active_users > 0
       THEN cost_per_active_user
        ELSE NULL
    END AS allocated_cost_per_user,

    CASE
        WHEN daily_active_users = 0
        THEN daily_shared_cost
        ELSE 0
    END AS unallocated_shared_cost

FROM user_level_allocation
