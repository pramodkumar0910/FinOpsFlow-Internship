SELECT
    provider,
    cost_date,
    daily_shared_cost,
    total_allocated_cost,
    unallocated_shared_cost
FROM {{ ref('daily_unit_economics') }}
WHERE
    ABS(
        daily_shared_cost
        - total_allocated_cost
        - unallocated_shared_cost
    ) > 0.000001