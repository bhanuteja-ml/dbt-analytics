{# Generate a continuous monthly date spine between two dates (inclusive).
   Used by agg_monthly_claims so months with zero claims still appear
   as explicit zero rows instead of silently disappearing from reports. #}
{% macro month_spine(start_date, end_date) %}
    select cast(d as date) as month_start
    from generate_series(
        date_trunc('month', {{ start_date }}),
        date_trunc('month', {{ end_date }}),
        interval 1 month
    ) as t(d)
{% endmacro %}
