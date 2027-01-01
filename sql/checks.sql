-- Each check should return zero rows. Run after the refresh.
SELECT transaction_id, seq_no, count(*) AS copies FROM gold.gld_fact_order_items
GROUP BY transaction_id, seq_no HAVING count(*) <> 1 OR transaction_id IS NULL OR seq_no IS NULL;

SELECT f.transaction_id, f.seq_no FROM gold.gld_fact_order_items f
LEFT JOIN gold.gld_dim_products p USING (product_id)
LEFT JOIN gold.gld_dim_date d USING (date_id)
LEFT JOIN gold.gld_dim_customers c USING (customer_id)
WHERE p.product_id IS NULL OR d.date_id IS NULL OR c.customer_id IS NULL;

SELECT transaction_id, seq_no FROM gold.fact_transactions_denorm
GROUP BY transaction_id, seq_no HAVING count(*) <> 1;
