-- Intermediate: claim headers enriched with rolled-up amounts and
-- adjudication flags. This is the single claim-grain dataset the marts
-- build from, so fact/dimension logic never re-derives amounts.
with claims as (
    select * from {{ ref('stg_claims') }}
),

rolled_up as (
    select * from {{ ref('int_claim_lines_rolled_up') }}
)

select
    claims.claim_id,
    claims.member_id,
    claims.provider_id,
    claims.claim_date,
    claims.received_date,
    claims.claim_status,
    claims.updated_at,
    coalesce(rolled_up.line_count, 0) as line_count,
    coalesce(rolled_up.total_units, 0) as total_units,
    coalesce(rolled_up.billed_amount, 0) as billed_amount,
    coalesce(rolled_up.allowed_amount, 0) as allowed_amount,
    coalesce(rolled_up.paid_amount, 0) as paid_amount,
    rolled_up.paid_to_allowed_ratio,
    claims.claim_status in ('paid', 'adjusted') as is_paid_claim,
    claims.claim_status = 'denied' as is_denied_claim,
    datediff('day', claims.claim_date, claims.received_date) as days_to_receive
from claims
left join rolled_up using (claim_id)
