-- Mart: claim-grain fact table, loaded incrementally.
-- Watermark: source updated_at, with a 30-day lookback window.
-- A strict "newer than max(updated_at)" filter would silently drop
-- late-arriving claims whose source timestamp lands below the current
-- watermark; the lookback re-processes a trailing window instead, and
-- the delete+insert upsert on claim_id makes re-processing idempotent.
{{ config(
    materialized='incremental',
    unique_key='claim_id',
    incremental_strategy='delete+insert',
    on_schema_change='append_new_columns'
) }}

select
    claim_id,
    member_id,
    provider_id,
    claim_date,
    received_date,
    claim_status,
    is_paid_claim,
    is_denied_claim,
    line_count,
    total_units,
    billed_amount,
    allowed_amount,
    paid_amount,
    paid_to_allowed_ratio,
    days_to_receive,
    updated_at
from {{ ref('int_claims_with_amounts') }}
{% if is_incremental() %}
where updated_at > (select coalesce(max(updated_at), timestamp '1900-01-01') - interval 30 day from {{ this }})
{% endif %}
