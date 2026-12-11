{# Convert an integer cents column to a decimal dollars value.
   Money is stored as integer cents in the raw layer to avoid float
   rounding; conversion happens once, here, at the staging boundary. #}
{% macro cents_to_dollars(cents_column) %}
    ({{ cents_column }} / 100.0)::decimal(12, 2)
{% endmacro %}
