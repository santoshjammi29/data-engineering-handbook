SELECT
    order_id,
    customer_id,
    CAST(amount_cents AS DOUBLE) / 100.0 AS amount_eur,
    CAST(order_ts AS TIMESTAMP) AS order_ts
FROM (
    VALUES
        (1, 'C1', 12500, '2026-12-01 09:00:00'),
        (2, 'C2', 4900,  '2026-12-01 10:15:00'),
        (3, 'C1', 8100,  '2026-12-02 14:30:00')
) AS raw_orders(order_id, customer_id, amount_cents, order_ts)
