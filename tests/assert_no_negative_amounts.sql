-- Singular test: no negative money anywhere in the fact table.
-- Staging drops invalid negative-paid source lines; this test is the
-- contract that keeps that guarantee true if staging logic ever changes.
select claim_id, billed_amount, allowed_amount, paid_amount
from {{ ref('fct_claims') }}
where billed_amount < 0
   or allowed_amount < 0
   or paid_amount < 0
