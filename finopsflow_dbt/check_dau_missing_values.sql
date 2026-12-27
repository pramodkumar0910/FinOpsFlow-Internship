SELECT 'saas_users' AS table_name,
       COUNT(*) AS total_rows,
       COUNT(*) FILTER (WHERE user_id IS NULL) AS missing_user_id,
       COUNT(*) FILTER (WHERE signup_date IS NULL) AS missing_signup_date,
       COUNT(*) FILTER (WHERE country IS NULL) AS missing_country
FROM saas_users

UNION ALL

SELECT 'saas_plans',
       COUNT(*),
       COUNT(*) FILTER (WHERE plan_id IS NULL),
       COUNT(*) FILTER (WHERE plan_name IS NULL),
       COUNT(*) FILTER (WHERE monthly_price IS NULL)
FROM saas_plans

UNION ALL

SELECT 'saas_subscriptions',
       COUNT(*),
       COUNT(*) FILTER (WHERE subscription_id IS NULL),
       COUNT(*) FILTER (WHERE user_id IS NULL),
       COUNT(*) FILTER (WHERE plan_id IS NULL)
FROM saas_subscriptions

UNION ALL

SELECT 'saas_activity_events',
       COUNT(*),
       COUNT(*) FILTER (WHERE event_id IS NULL),
       COUNT(*) FILTER (WHERE user_id IS NULL),
       COUNT(*) FILTER (WHERE event_timestamp IS NULL)
FROM saas_activity_events;
