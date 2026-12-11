-- Singular test: the monthly aggregate must reconcile to the fact table.
-- If the spine join or grouping ever drops/duplicates a claim, the
-- monthly paid total will drift from the fact total and this fails.
with fact_total as (
    select sum(paid_amount) as paid_total from {{ ref('fct_claims') }}
),

agg_total as (
    select sum(paid_amount) as paid_total from {{ ref('agg_monthly_claims') }}
)

select
    fact_total.paid_total as fact_paid_total,
    agg_total.paid_total as agg_paid_total
from fact_total
cross join agg_total
where abs(fact_total.paid_total - agg_total.paid_total) > 0.01
