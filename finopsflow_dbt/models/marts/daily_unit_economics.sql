
-- Daily SaaS unit economics by cloud provider.
-- Shared Compute and Databases costs are allocated equally
-- across the active users recorded on each billing date.

SELECT
    provider,
    cost_date,

    MAX(daily_shared_cost) AS daily_shared_cost,

    MAX(daily_active_users) AS daily_active_users,

    ROUND(
        MAX(daily_shared_cost) /
        NULLIF(MAX(daily_active_users), 0),
        4
    ) AS daily_cost_per_active_user,

   COALESCE(SUM(allocated_cost_per_user), 0) AS total_allocated_cost,

    ROUND(
        MAX(unallocated_shared_cost),
        2
    ) AS unallocated_shared_cost

FROM {{ ref('int_cost_per_active_user') }}

GROUP BY
    provider,
    cost_date
