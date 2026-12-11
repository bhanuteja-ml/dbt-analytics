-- Singular test: a plan never pays more than was billed on a claim.
-- paid > billed would indicate an adjudication or rollup defect.
select claim_id, billed_amount, paid_amount
from {{ ref('fct_claims') }}
where paid_amount > billed_amount
