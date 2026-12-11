-- Mart: monthly claims summary.
-- A generated month spine guarantees every month in the fact's date range
-- appears exactly once — months with no claims show explicit zeros rather
-- than vanishing, which matters for trend reporting.
with bounds as (
    select
        min(claim_date) as min_claim_date,
        max(claim_date) as max_claim_date
    from {{ ref('fct_claims') }}
),

spine as (
    select month_start
    from ({{ month_spine('(select min_claim_date from bounds)', '(select max_claim_date from bounds)') }})
),

monthly as (
    select
        date_trunc('month', claim_date) as month_start,
        count(*) as claim_count,
        sum(case when is_paid_claim then 1 else 0 end) as paid_claim_count,
        sum(case when is_denied_claim then 1 else 0 end) as denied_claim_count,
        sum(billed_amount) as billed_amount,
        sum(allowed_amount) as allowed_amount,
        sum(paid_amount) as paid_amount,
        avg(days_to_receive) as avg_days_to_receive
    from {{ ref('fct_claims') }}
    group by 1
)

select
    spine.month_start,
    coalesce(monthly.claim_count, 0) as claim_count,
    coalesce(monthly.paid_claim_count, 0) as paid_claim_count,
    coalesce(monthly.denied_claim_count, 0) as denied_claim_count,
    coalesce(monthly.billed_amount, 0) as billed_amount,
    coalesce(monthly.allowed_amount, 0) as allowed_amount,
    coalesce(monthly.paid_amount, 0) as paid_amount,
    monthly.avg_days_to_receive
from spine
left join monthly using (month_start)
order by spine.month_start
