
-- Monthly SaaS unit economics by cloud provider.
-- Monthly active users are counted distinctly across the month.
-- Costs are summed only across dates with available billing data.

WITH monthly_costs AS (
    SELECT
        provider,
        DATE_TRUNC('month', cost_date)::DATE AS cost_month,
        SUM(daily_shared_cost) AS monthly_shared_cost,
        SUM(total_allocated_cost) AS monthly_allocated_cost,
        SUM(unallocated_shared_cost) AS monthly_unallocated_cost
    FROM {{ ref('daily_unit_economics') }}
    GROUP BY
        provider,
        DATE_TRUNC('month', cost_date)
),

monthly_active_users AS (
    SELECT
        provider,
        DATE_TRUNC('month', cost_date)::DATE AS cost_month,
        COUNT(DISTINCT user_id) AS monthly_active_users
    FROM {{ ref('int_cost_per_active_user') }}
    WHERE user_id IS NOT NULL
    GROUP BY
        provider,
        DATE_TRUNC('month', cost_date)
)

SELECT
    c.provider,
    c.cost_month,
    ROUND(c.monthly_shared_cost, 2) AS monthly_shared_cost,
    COALESCE(u.monthly_active_users, 0) AS monthly_active_users,

    ROUND(
        c.monthly_shared_cost /
        NULLIF(u.monthly_active_users, 0),
        4
    ) AS monthly_cost_per_active_user,

    ROUND(c.monthly_allocated_cost, 2) AS monthly_allocated_cost,
    ROUND(c.monthly_unallocated_cost, 2) AS monthly_unallocated_cost

FROM monthly_costs c
LEFT JOIN monthly_active_users u
    ON c.provider = u.provider
   AND c.cost_month = u.cost_month
