"""Databricks full refresh. Use a dedicated catalog with disposable tables."""
import json
import re
from pathlib import Path
from pyspark.sql import functions as F

ROOT = Path(__file__).resolve().parents[1]


def run(spark, catalog, raw):
    if not re.fullmatch(r'[a-zA-Z_][a-zA-Z_0-9]*', catalog):
        raise ValueError('Invalid catalog identifier')
    spark.sql(f'USE CATALOG {catalog}')
    for layer in ('bronze', 'silver', 'gold'):
        spark.sql(f'CREATE SCHEMA IF NOT EXISTS {layer}')

    def save(frame, layer, name):
        target = f'{catalog}.{layer}.{name}'
        frame.write.format('delta').mode('overwrite').option('overwriteSchema', 'true').saveAsTable(target)
        return spark.table(target)

    def ingest(name):
        folder = 'order_items/landing' if name == 'order_items' else name
        frame = spark.read.option('header', True).option('mode', 'FAILFAST').csv(
            f'{raw.rstrip("/")}/{folder}/*.csv')
        frame = frame.withColumn('_source_file', F.col('_metadata.file_path'))
        return save(frame.withColumn('_ingested_at', F.current_timestamp()), 'bronze', 'brz_' + name)

    def silver(name, frame):
        return save(frame, 'silver', 'slv_' + name)

    def gold(name, frame):
        return save(frame, 'gold', 'gld_' + name)

    # Dimensions: preserve original spelling corrections and fallback labels.
    brands = silver('brands', ingest('brands')
        .withColumn('brand_name', F.trim('brand_name'))
        .withColumn('brand_code', F.regexp_replace('brand_code', '[^A-Za-z0-9]', ''))
        .replace({'GROCERY':'GRCY','BOOKS':'BKS','TOYS':'TOY'}, subset=['category_code']))
    categories = silver('category', ingest('category')
        .withColumn('category_code', F.upper('category_code')).dropDuplicates(['category_code']))
    products = silver('products', ingest('products')
        .withColumn('weight_grams', F.regexp_replace('weight_grams','g','').cast('int'))
        .withColumn('length_cm', F.regexp_replace('length_cm',',','.').cast('double'))
        .withColumn('width_cm', F.col('width_cm').cast('double'))
        .withColumn('height_cm', F.col('height_cm').cast('double'))
        .withColumn('rating_count', F.coalesce(F.abs(F.col('rating_count').cast('int')), F.lit(0)))
        .withColumn('brand_code', F.upper('brand_code'))
        .withColumn('category_code', F.upper('category_code'))
        .replace({'Coton':'Cotton','Alumium':'Aluminum','Ruber':'Rubber'}, subset=['material']))
    lookup = brands.join(categories, 'category_code').select('brand_code','brand_name','category_name')
    gold('dim_products', products.join(lookup,'brand_code','left')
         .fillna('Not Available', subset=['brand_name','category_name']))
    customers = silver('customers', ingest('customers').dropna(subset=['customer_id'])
                       .fillna({'phone':'Not Available'}))
    import csv
    with (ROOT / 'config/regions.csv').open() as file:
        regions = spark.createDataFrame(list(csv.DictReader(file)))
    gold('dim_customers', customers.drop('phone').join(regions,['country','state'],'left')
         .fillna({'region':'Other'}))
    dates = silver('calendar', ingest('date')
        .withColumn('date', F.to_date('date','dd-MM-yyyy')).dropDuplicates(['date'])
        .withColumn('day_name', F.initcap('day_name'))
        .withColumn('week', F.concat(F.lit('Week'), F.abs(F.col('week_of_year').cast('int')), F.lit('-'), 'year'))
        .withColumn('quarter', F.concat(F.lit('Q'),'quarter',F.lit('-'),'year')).drop('week_of_year'))
    gold('dim_date', dates.withColumn('date_id', F.date_format('date','yyyyMMdd').cast('int'))
         .withColumn('month_name', F.date_format('date','MMMM'))
         .withColumn('is_weekend', F.col('day_name').isin('Saturday','Sunday').cast('int')))

    # Preserve the academic order-line grain and whole-unit ceiling rules.
    lines = ingest('order_items').dropDuplicates(['order_id','item_seq'])
    lines = (lines.withColumn('quantity', F.expr("cast(if(quantity='Two','2',quantity) as int)"))
        .withColumn('unit_price', F.regexp_replace('unit_price','[$]','').cast('double'))
        .withColumn('discount_pct', F.regexp_replace('discount_pct','%','').cast('double'))
        .withColumn('tax_amount', F.regexp_replace('tax_amount','[^0-9.-]','').cast('double'))
        .withColumn('coupon_code', F.lower(F.trim('coupon_code')))
        .replace({'web':'Website','app':'Mobile'}, subset=['channel'])
        .withColumn('dt', F.to_date('dt','yyyy-MM-dd'))
        .withColumn('order_ts', F.expr("""coalesce(try_to_timestamp(order_ts,'yyyy-MM-dd HH:mm:ss'),
                                          try_to_timestamp(order_ts,'dd-MM-yyyy HH:mm'))"""))
        .withColumn('item_seq', F.col('item_seq').cast('int'))
        .withColumn('processed_time', F.current_timestamp()))
    lines = silver('order_items', lines)
    rates = json.loads((ROOT / 'config/fx.json').read_text())
    fx = spark.createDataFrame([(key,float(value)) for key,value in rates.items()], ['ccy','rate'])
    priced = (lines.join(F.broadcast(fx), F.upper(F.trim('unit_price_currency')) == fx.ccy,'left')
        .withColumn('gross_amount', F.col('quantity') * F.col('unit_price'))
        .withColumn('discount_amount', F.ceil(F.col('gross_amount') * F.col('discount_pct') / 100))
        .withColumn('net_amount', F.expr('gross_amount - discount_amount + tax_amount'))
        .withColumn('net_amount_inr', F.ceil(F.col('net_amount') * F.col('rate')))
        .withColumn('coupon_flag', F.col('coupon_code').isNotNull().cast('int'))
        .withColumn('date_id', F.date_format('dt','yyyyMMdd').cast('int')))
    if priced.filter('rate is null or order_ts is null or net_amount_inr is null').take(1):
        raise ValueError('Missing FX, invalid timestamp or incomplete amount')
    gold('fact_order_items', priced.selectExpr('date_id','dt as transaction_date',
        'order_ts as transaction_ts','order_id as transaction_id','customer_id','item_seq as seq_no',
        'product_id','channel','coupon_code','coupon_flag','unit_price_currency','quantity',
        'unit_price','gross_amount','discount_pct as discount_percent','discount_amount',
        'tax_amount','net_amount','net_amount_inr'))
    spark.sql((ROOT / 'sql/reporting.sql').read_text())
