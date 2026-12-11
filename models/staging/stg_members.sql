-- Staging: one row per member.
-- Cleaning rules:
--   * collapse duplicate source rows, keeping the latest updated_at per member
--   * trim names, normalize state to uppercase two-letter code
--   * empty gender strings become null (unknown), never guessed
-- depends_on: {{ ref('raw_members') }}
with source as (
    select * from {{ source('raw', 'raw_members') }}
),

deduped as (
    select
        *,
        row_number() over (
            partition by member_id
            order by updated_at desc
        ) as rn
    from source
)

select
    member_id,
    trim(first_name) as first_name,
    trim(last_name) as last_name,
    date_of_birth,
    nullif(trim(gender), '') as gender,
    upper(trim(state)) as state,
    lower(trim(plan_type)) as plan_type,
    enrolled_date,
    updated_at
from deduped
where rn = 1
