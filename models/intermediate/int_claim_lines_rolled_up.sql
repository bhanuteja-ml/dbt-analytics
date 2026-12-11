-- Intermediate: claim lines rolled up to one row per claim.
-- The inner join to stg_claims is deliberate: orphan lines whose claim_id
-- has no matching claim header are excluded here, so they can never reach
-- the fact table. A singular test (assert_no_orphan_lines_in_fct) proves it.
with lines as (
    select * from {{ ref('stg_claim_lines') }}
),

claims as (
    select claim_id from {{ ref('stg_claims') }}
),

valid_lines as (
    select lines.*
    from lines
    inner join claims using (claim_id)
)

select
    claim_id,
    count(*) as line_count,
    sum(units) as total_units,
    sum(billed_amount) as billed_amount,
    sum(allowed_amount) as allowed_amount,
    sum(paid_amount) as paid_amount,
    case
        when sum(allowed_amount) > 0
            then round(sum(paid_amount) / sum(allowed_amount), 4)
    end as paid_to_allowed_ratio
from valid_lines
group by claim_id
