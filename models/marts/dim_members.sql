-- Mart: current member dimension.
-- Attributes come from the SCD2 snapshot's current rows (dbt_valid_to is
-- null), so the dimension always reflects the latest known member state
-- while snap_members retains full history. Lifetime claim aggregates are
-- joined in for analyst convenience.
with current_members as (
    select *
    from {{ ref('snap_members') }}
    where dbt_valid_to is null
),

member_claims as (
    select
        member_id,
        count(*) as lifetime_claim_count,
        sum(paid_amount) as lifetime_paid_amount,
        max(claim_date) as last_claim_date
    from {{ ref('int_claims_with_amounts') }}
    group by member_id
)

select
    current_members.member_id,
    current_members.first_name,
    current_members.last_name,
    current_members.date_of_birth,
    current_members.gender,
    current_members.state,
    current_members.plan_type,
    current_members.enrolled_date,
    coalesce(member_claims.lifetime_claim_count, 0) as lifetime_claim_count,
    coalesce(member_claims.lifetime_paid_amount, 0) as lifetime_paid_amount,
    member_claims.last_claim_date
from current_members
left join member_claims using (member_id)
