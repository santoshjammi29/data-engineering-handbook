-- Consumer mart referencing producer public contract by explicit version
select
    order_date,
    round(sum(net_amount_eur), 2) as daily_revenue_eur,
    count(distinct order_id) as order_count
from {{ ref('sales_producer', 'fct_orders', v=1) }}
group by 1
