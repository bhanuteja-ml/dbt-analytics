{# Use the custom schema name verbatim (raw / staging / intermediate / marts)
   instead of dbt's default "<target_schema>_<custom_schema>" concatenation.
   Keeps the local DuckDB layout readable and mirrors how a warehouse
   would be organized. #}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}
