-- Staging: one row per claim header.
-- Cleaning rules:
--   * collapse duplicate claim rows, keeping the latest updated_at
--   * normalize status casing/whitespace
-- Money lives on claim lines; this model carries keys, dates, and status.
-- depends_on: {{ ref('raw_claims') }}
with source as (
    select * from {{ source('raw', 'raw_claims') }}
),

deduped as (
    select
        *,
        row_number() over (
            partition by claim_id
            order by updated_at desc
        ) as rn
    from source
)

select
    claim_id,
    member_id,
    provider_id,
    claim_date,
    received_date,
    lower(trim(status)) as claim_status,
    updated_at
from deduped
where rn = 1
