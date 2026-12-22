{{ config(
    materialized='table',
    contract={'enforced': true}
) }}

SELECT
    CAST(order_id AS INTEGER) AS order_id,
    CAST(customer_id AS VARCHAR) AS customer_id,
    CAST(amount_eur AS DOUBLE) AS amount_eur,
    CAST(order_ts AS TIMESTAMP) AS order_ts
FROM {{ ref('stg_orders') }}
