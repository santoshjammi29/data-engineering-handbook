-- Public contract-enforced mart (v1/v2 grain: 1 row per order_id)
select
    cast(order_id as varchar) as order_id,
    cast(customer_id as varchar) as customer_id,
    cast(order_date as date) as order_date,
    cast(amount_cents as decimal(18, 2)) / 100.0 as net_amount_eur,
    'EUR' as currency_code
from {{ source('raw_sales', 'orders') }}
where status in ('PAID', 'SETTLED')
