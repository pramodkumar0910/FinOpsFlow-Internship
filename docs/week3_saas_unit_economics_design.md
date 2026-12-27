# Week 3 - SaaS Unit Economics Design

## 1. Project Objective

FinOpsFlow combines real cloud billing data with application telemetry
to demonstrate usage-weighted cloud cost allocation.

The objective is to estimate:
- Cost per Active User
- Cost per Active Premium User
- Daily allocated infrastructure cost
- Differences in estimated cost allocation between Free and Premium users

The application telemetry in this phase is simulated.
It must never be presented as actual customer telemetry.

## 2. Data Source Strategy

### 2.1 Real Cloud Billing Data

Existing AWS and Azure billing data will remain unchanged.

The existing DuckDB database is:
data/processed/finopsflow.duckdb

The intermediate dbt model is:
int_cloud_costs

Relevant columns:
- provider
- account_id
- service_category
- cost_date
- billed_cost
- effective_cost
- source_dataset

The effective_cost column is the selected cost basis.

### 2.2 Billing Data Findings

The inspected eligible service categories are Compute and Databases.

AWS:
- Compute effective cost: 4999.07
- Databases effective cost: 8165.75
- Available dates: 2026-11-01 to 2026-11-30
- Number of distinct billing dates: 30

Microsoft:
- Compute effective cost: 4878.05
- Databases effective cost: 3372.88
- Available dates: 2024-06-01 to 2024-06-19
- Number of distinct billing dates: 19

Total eligible effective cost:
21415.75

These values are in the source data cost units.
A common currency has not yet been established.

There are 49 available billing dates across two separate periods.
The billing dates are not continuous across the simulation period.

Missing billing dates must not be interpreted as zero-cost dates.

### 2.3 Eligible Cost Categories

Initial eligible categories:
- Compute
- Databases

Initially excluded categories:
- Storage
- Analytics
- Networking
- Other
- Web
- Integration
- Management and Governance
- AI and Machine Learning
- Security
- Developer Tools

This is an initial allocation scope.
The category-level classification does not prove that every record
directly supports the simulated SaaS application.

## 3. Simulated SaaS Telemetry

We will generate 10,000 simulated SaaS users.

Simulation date range:
2024-06-01 to 2026-11-30

The generated records must be clearly identified as synthetic.

The simulation must not modify or replace the original billing records.

## 4. Planned Data Tables

### 4.1 saas_users

Purpose: Store simulated user profiles.

Columns:
- user_id: Unique simulated user identifier
- signup_date: User registration date
- country: Simulated country
- created_at: Record creation timestamp

### 4.2 saas_plans

Purpose: Store subscription plan definitions.

Columns:
- plan_id: Unique plan identifier
- plan_name: Free or Premium
- monthly_price: Simulated plan price
- billing_period: Subscription billing period

Plan prices are simulation assumptions, not real commercial prices.

### 4.3 saas_subscriptions

Purpose: Store subscription history.

Columns:
- subscription_id: Unique subscription record identifier
- user_id: Reference to saas_users
- plan_id: Reference to saas_plans
- start_date: Subscription effective start date
- end_date: Subscription effective end date
- status: Subscription status

A user may have multiple subscription records over time.

A user may change from Free to Premium.
Subscription history must be retained.

### 4.4 saas_activity_events

Purpose: Store simulated application activity.

Columns:
- event_id: Unique activity event identifier
- user_id: Reference to saas_users
- event_timestamp: Event timestamp
- event_type: Type of application activity
- usage_points: Simulated weight assigned to the activity event
- event_date: Calendar date of the activity

## 5. Initial Activity Weight Assumptions

Activity events will receive simulated usage points.

| Activity | Usage points |
|---|---:|
| Login | 1 |
| API request | 2 |
| File upload/download | 3 |
| Compute-intensive task | 5 |

These weights are illustrative allocation assumptions.
They are not actual CPU, memory, storage, or network measurements.

The weights must be documented and configurable.

## 6. User Activity Rules

A user is active on a date if at least one valid activity event
exists for that user on that date.

Multiple events by the same user on the same date contribute
to that user's total usage points.

However, the user is counted only once in active-user counts.

Premium status must be checked against subscription history.

A user qualifies as an Active Premium User only when:
- The user has activity on the date.
- A Premium subscription is valid on that date.
- The subscription is not expired or cancelled before that date.

Subscription date-boundary rules must be implemented consistently.

## 7. Usage-Weighted Cost Allocation

Only eligible Compute and Databases costs are included initially.

For each provider and billing date:

User usage share:

User usage points divided by total usage points
of all eligible active users.

User allocated cost:

Daily eligible cloud cost multiplied by user usage share.

The sum of all user allocations for a billing date
must equal that date's eligible cloud cost,
subject only to numerical rounding.

Free and Premium users both participate in the shared
infrastructure allocation.

## 8. Unit Economics Metrics

Cost per Active User:

Total eligible daily cloud cost divided by
the distinct number of active users on that date.

Cost per Active Premium User:

Total cost allocated to active Premium users divided by
the distinct number of active Premium users on that date.

The Premium metric must not divide the entire cloud bill
by Premium user count.

If there are no active Premium users on a date,
the Premium metric must be NULL or unavailable,
not zero.

## 9. Billing Date Join Strategy

User activity and cloud billing data will be joined by calendar date.

Calculations must only be performed on dates with actual
eligible billing records.

The two observed billing periods are:
- Microsoft: 2024-06-01 through 2024-06-19
- AWS: 2026-11-01 through 2026-11-30

Do not interpolate missing billing dates.
Do not fabricate cloud costs for dates without billing records.

Provider-specific costs must remain identifiable.
Any combined-provider metric must clearly disclose its scope.

## 10. Data Quality and Validation

The implementation must validate:

- Exactly 10,000 distinct simulated users.
- Unique user identifiers.
- Unique subscription and event identifiers.
- Valid user and plan references.
- Valid subscription date ranges.
- No activity before user signup.
- Valid activity event types.
- Non-negative usage points.
- Correct Premium subscription eligibility by date.
- One active-user count per user per date.
- No duplicate user-date allocation records.
- No allocation on dates without eligible billing costs.
- Sum of allocated costs reconciles to eligible daily costs.
- No division by zero.
- Existing real billing tables remain unchanged.

## 11. Technology Architecture

Database: DuckDB

Transformation: dbt

Backend: Python and FastAPI

Frontend: React

The existing billing and dbt models will be reused.

New simulation tables and allocation models will be added
without replacing existing billing tables.

The solution should remain lightweight for a Windows system
with approximately 8 GB RAM.

## 12. Reporting and Interpretation

The dashboard will distinguish:
- Real AWS and Azure billing costs.
- Simulated SaaS user activity.
- Simulated subscription tiers.
- Estimated usage-weighted cost allocation.
- Cost per Active User.
- Cost per Active Premium User.

All simulation-based metrics must carry a clear disclosure.

These estimates demonstrate an allocation methodology.
They do not establish actual per-customer infrastructure costs.

## 13. Implementation Sequence

1. Finalize and review this design.
2. Generate 10,000 simulated user profiles.
3. Generate Free and Premium plan definitions.
4. Generate subscription histories.
5. Generate daily application activity.
6. Validate simulated data.
7. Load simulation tables into DuckDB.
8. Develop dbt unit economics transformations.
9. Test allocation reconciliation.
10. Expose optimized results through FastAPI.
11. Build React dashboard visualizations.
12. Verify the complete workflow.

## 14. Current Day 1 Status

Completed:
- Inspected existing project structure.
- Inspected dbt configuration.
- Inspected existing DuckDB schema.
- Identified available service categories.
- Identified eligible initial cost categories.
- Inspected daily billing coverage.
- Investigated the June 19 Microsoft cost variation.
- Confirmed that SaaS simulation tables do not yet exist.
- Selected usage-weighted allocation.
- Agreed to simulate 10,000 users.

Pending:
- Save and verify this design document.
- Review the design before implementing simulation data.

## 15. Allocation Safeguards and Reconciliation

### 15.1 Provider-Level Allocation

Cost allocation must be performed separately for each provider
and billing date.

AWS costs must only be allocated against the eligible AWS
activity allocation pool.

Microsoft costs must only be allocated against the eligible
Microsoft activity allocation pool.

Provider costs must never be accidentally combined before
the allocation calculation.

### 15.2 Reconciliation Rules

For every provider and billing date:

Sum of all user-level allocated costs must equal
the provider's eligible effective cost.

The difference between source cost and allocated cost
must be zero within an explicitly defined numerical tolerance.

### 15.3 Usage Point Calculation

Usage points must be calculated from the configured
activity event weights.

A user's daily usage points equal the sum of the weights
of that user's valid events on that date.

The total daily usage points equal the sum of usage points
for all eligible active users in the allocation pool.

### 15.4 Premium Eligibility

Premium status must be evaluated for the exact activity date.

A user must have a valid Premium subscription on that date
to qualify as an Active Premium User.

Subscription date boundaries must be handled consistently.

### 15.5 Allocation Restrictions

No allocation is permitted when:
- No eligible billing record exists for the provider and date.
- The total usage points for the allocation pool are zero.
- The user's activity is invalid or occurs before signup.

The implementation must report these conditions rather than
silently generating misleading unit economics metrics.


## 16. Subscription Lifecycle Simulation Rules

The simulated subscription system must support subscription history.

- Every user starts with the Free plan.
- Users may upgrade from Free to Premium.
- Premium subscriptions may be cancelled.
- After cancellation, the user returns to the Free plan.
- Users may subscribe to Premium again after cancellation.
- Every Premium subscription period must be stored as a separate
  record in saas_subscriptions.
- A user cannot have overlapping Premium subscription periods.
- A subscription cannot start before the user's signup date.
- Premium eligibility must be evaluated using the activity date.
- Subscription history must not be overwritten when a user changes plans.

The simulation must preserve valid subscription date boundaries
and accurately identify Active Premium Users on each date.

## 17. Simulation Configuration

The initial simulation will use the following reproducible settings:

| Setting | Value |
|---|---:|
| Total simulated users | 10,000 |
| Simulation start date | 2024-06-01 |
| Simulation end date | 2026-11-30 |
| Daily active-user rate | 5% |
| Premium conversion rate | 30% |
| Events per active user per day | 2–4 |
| Random seed | 42 |
| Subscription lifecycle | Upgrade, cancel, and re-subscribe |

### 17.1 Generation Strategy

- Generate simulated users and subscription history across the
  complete simulation period.
- Generate activity events in batches to control memory usage.
- Store generated activity data in Parquet before loading it
  into DuckDB.
- Use a fixed random seed to make generated data reproducible.
- Assign usage points according to the configured event weights.

### 17.2 Billing Date Restrictions

Generate activity throughout the simulation period, but calculate
cloud cost allocations only for dates with eligible billing records.

Do not interpret missing billing dates as zero-cost dates.
Do not interpolate missing cloud costs.

All simulated telemetry and resulting unit economics estimates
must be clearly identified as synthetic estimates.
