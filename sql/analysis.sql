-- Tax-inclusive amounts, converted at the fixed project rates.
SELECT date_trunc('month', transaction_date) AS month_start, channel,
       count(*) AS lines, count(DISTINCT transaction_id) AS orders,
       sum(net_amount_inr) AS net_inr
FROM gold.fact_transactions_denorm GROUP BY 1,2 ORDER BY 1,2;

SELECT product_id, brand_name, category_name, sum(net_amount_inr) AS net_inr
FROM gold.fact_transactions_denorm
WHERE transaction_date >= DATE '2025-08-01' AND transaction_date < DATE '2025-09-01'
GROUP BY 1,2,3 ORDER BY net_inr DESC, product_id LIMIT 10;
