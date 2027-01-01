# Data dictionary

All sample CSVs have headers. Identifiers are strings unless stated otherwise. Bronze keeps source text plus _source_file and _ingested_at.

| Feed | Grain and fields | Silver and Gold semantics |
|---|---|---|
| brands | brand_code, brand_name, category_code | Strip punctuation from brand keys, trim names, correct three category aliases |
| category | category_code, category_name | Uppercase and deduplicate codes |
| products | product_id, sku, category_code, brand_code, color, size, material, weight_grams, length_cm, width_cm, height_cm, rating_count | Numeric dimensions, corrected spelling, absolute ratings with nulls set to zero. Gold adds brand and category names via brand code |
| customers | customer_id, phone, country_code, country, state | Drop null IDs. Gold omits phone and adds region from country/state, default Other |
| date | date, year, day_name, quarter, week_of_year | Parse dd-MM-yyyy. Gold date_id is integer yyyyMMdd. Adds month_name, is_weekend, quarter and week labels |
| order_items | order_id plus item_seq | Unique line within an order. Gold renames these transaction_id and seq_no |

Order attributes include customer_id, product_id, dt (transaction_date), order_ts (transaction_ts), channel, coupon_code and coupon_flag. Dates use yyyy-MM-dd. Timestamps accept yyyy-MM-dd HH:mm:ss or dd-MM-yyyy HH:mm. A non-null coupon sets the flag.

Quantity is an integer. unit_price_currency identifies the source currency for unit_price, gross_amount, discount_amount, tax_amount and net_amount. discount_pct becomes discount_percent in percentage points. Gross equals quantity times price. Discount rounds up to a whole currency unit. Net includes tax. net_amount_inr rounds converted net up again. The view adds calendar and product attributes plus hour_of_day.
