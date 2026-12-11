-- Mart: provider dimension with lifetime claim aggregates.
with providers as (
    select * from {{ ref('stg_providers') }}
),

provider_claims as (
    select
        provider_id,
        count(*) as lifetime_claim_count,
        sum(paid_amount) as lifetime_paid_amount,
        avg(case when is_denied_claim then 1.0 else 0.0 end) as denial_rate
    from {{ ref('int_claims_with_amounts') }}
    group by provider_id
)

select
    providers.provider_id,
    providers.provider_name,
    providers.specialty,
    providers.state,
    coalesce(provider_claims.lifetime_claim_count, 0) as lifetime_claim_count,
    coalesce(provider_claims.lifetime_paid_amount, 0) as lifetime_paid_amount,
    provider_claims.denial_rate
from providers
left join provider_claims using (provider_id)
