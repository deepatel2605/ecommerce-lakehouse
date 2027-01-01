CREATE OR REPLACE VIEW gold.fact_transactions_denorm AS
SELECT f.*, d.year, d.month_name, d.day_name, d.is_weekend, d.quarter, d.week,
       p.sku, p.category_code, p.category_name, p.brand_code, p.brand_name,
       p.color, p.size, p.rating_count, hour(f.transaction_ts) AS hour_of_day
FROM gold.gld_fact_order_items f
JOIN gold.gld_dim_date d ON d.date_id = f.date_id
JOIN gold.gld_dim_products p ON p.product_id = f.product_id
