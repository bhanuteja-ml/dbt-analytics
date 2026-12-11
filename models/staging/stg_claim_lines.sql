-- Staging: one row per claim line, amounts converted from cents to dollars.
-- Cleaning rules:
--   * collapse duplicate lines by line_id
--   * drop invalid lines with negative paid amounts (source data errors;
--     a paid amount below zero is not a real adjudication outcome)
-- Orphan lines (claim_id with no matching claim) are NOT dropped here;
-- they are excluded by the inner join in the intermediate rollup, and a
-- singular test proves none reach the fact table.
-- depends_on: {{ ref('raw_claim_lines') }}
with source as (
    select * from {{ source('raw', 'raw_claim_lines') }}
),

deduped as (
    select
        *,
        row_number() over (partition by line_id) as rn
    from source
    where paid_cents >= 0
)

select
    line_id,
    claim_id,
    procedure_code,
    units,
    {{ cents_to_dollars('billed_cents') }} as billed_amount,
    {{ cents_to_dollars('allowed_cents') }} as allowed_amount,
    {{ cents_to_dollars('paid_cents') }} as paid_amount
from deduped
where rn = 1
