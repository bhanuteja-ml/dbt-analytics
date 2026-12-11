-- Staging: one row per provider.
-- Cleaning rules: trim names, normalize state, empty specialty -> null.
-- depends_on: {{ ref('raw_providers') }}
select
    provider_id,
    trim(provider_name) as provider_name,
    nullif(trim(specialty), '') as specialty,
    upper(trim(state)) as state,
    updated_at
from {{ source('raw', 'raw_providers') }}
