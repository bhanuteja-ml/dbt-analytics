-- Singular test: orphan claim lines (claim_id with no claim header in
-- staging) must never reach the intermediate rollup — and therefore
-- never the fact table. The raw data deliberately contains orphans;
-- this test proves the inner-join exclusion keeps working.
select rolled_up.claim_id
from {{ ref('int_claim_lines_rolled_up') }} as rolled_up
inner join {{ ref('stg_claim_lines') }} as lines
    on lines.claim_id = rolled_up.claim_id
left join {{ ref('stg_claims') }} as claims
    on claims.claim_id = lines.claim_id
where claims.claim_id is null
