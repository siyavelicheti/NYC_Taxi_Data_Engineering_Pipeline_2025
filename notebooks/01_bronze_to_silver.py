# Databricks notebook source
# Widgets: configure paths for your ADLS Gen2 account/container.
dbutils.widgets.text("storage_account", "YOUR_STORAGE_ACCOUNT")
dbutils.widgets.text("bronze_container", "bronze")
dbutils.widgets.text("silver_container", "silver")
dbutils.widgets.text("year", "2025")
dbutils.widgets.text("month", "01")

storage = dbutils.widgets.get("storage_account")
bronze_container = dbutils.widgets.get("bronze_container")
silver_container = dbutils.widgets.get("silver_container")
year = dbutils.widgets.get("year")
month = dbutils.widgets.get("month")

# Configure authentication using an Access Connector / managed identity,
# or a service principal with secrets retrieved from Key Vault.
bronze_root = f"abfss://{bronze_container}@{storage}.dfs.core.windows.net/"
silver_root = f"abfss://{silver_container}@{storage}.dfs.core.windows.net/"

from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, DoubleType

# The source API schema can evolve. This declared contract documents the core
# fields used by the project; additional source columns are retained by inference.
core_schema = StructType([
    StructField("vendorid", StringType(), True),
    StructField("lpep_pickup_datetime", StringType(), True),
    StructField("lpep_dropoff_datetime", StringType(), True),
    StructField("pulocationid", StringType(), True),
    StructField("dolocationid", StringType(), True),
    StructField("passenger_count", DoubleType(), True),
    StructField("trip_distance", DoubleType(), True),
    StructField("fare_amount", DoubleType(), True),
    StructField("tip_amount", DoubleType(), True),
    StructField("total_amount", DoubleType(), True),
    StructField("payment_type", StringType(), True)
])

# Recursive directory reading supports nested year/month/ADF-generated folders.
raw = (spark.read.format("parquet")
       .option("recursiveFileLookup", "true")
       .load(bronze_root + f"year={year}/month={month}/"))

# Standardize all names to lowercase snake case.
for old in raw.columns:
    new = old.strip().lower().replace(" ", "_")
    if old != new:
        raw = raw.withColumnRenamed(old, new)

# Apply explicit casts and parse the pickup/dropoff timestamps.
df = (raw
      .withColumn("pickup_datetime", F.to_timestamp("lpep_pickup_datetime"))
      .withColumn("dropoff_datetime", F.to_timestamp("lpep_dropoff_datetime"))
      .withColumn("pickup_location_id", F.col("pulocationid").cast("int"))
      .withColumn("dropoff_location_id", F.col("dolocationid").cast("int"))
      .withColumn("passenger_count", F.col("passenger_count").cast("double"))
      .withColumn("trip_distance", F.col("trip_distance").cast("double"))
      .withColumn("fare_amount", F.col("fare_amount").cast("double"))
      .withColumn("tip_amount", F.col("tip_amount").cast("double"))
      .withColumn("total_amount", F.col("total_amount").cast("double")))

# Date extraction required by the brief.
df = (df.withColumn("pickup_day", F.dayofmonth("pickup_datetime"))
        .withColumn("pickup_month", F.month("pickup_datetime"))
        .withColumn("pickup_year", F.year("pickup_datetime"))
        .withColumn("pickup_date", F.to_date("pickup_datetime"))
        .withColumn("trip_duration_minutes",
                    (F.unix_timestamp("dropoff_datetime") -
                     F.unix_timestamp("pickup_datetime")) / 60.0))

# Demonstrate split() on a composite date string. This helper column is
# intentionally derived from the parsed timestamp; it is not a raw source field.
df = df.withColumn("pickup_datetime_text", F.date_format("pickup_datetime", "yyyy-MM-dd HH:mm:ss"))
df = df.withColumn("pickup_datetime_parts", F.split(F.col("pickup_datetime_text"), " "))
df = (df.withColumn("pickup_date_part", F.col("pickup_datetime_parts").getItem(0))
        .withColumn("pickup_time_part", F.col("pickup_datetime_parts").getItem(1))
        .drop("pickup_datetime_parts", "pickup_datetime_text"))

# Basic data-quality checks. Invalid rows are counted before filtering.
quality = df.agg(
    F.count("*").alias("input_rows"),
    F.sum(F.when(F.col("pickup_datetime").isNull() | F.col("dropoff_datetime").isNull(), 1).otherwise(0)).alias("invalid_timestamps"),
    F.sum(F.when(F.col("trip_distance") < 0, 1).otherwise(0)).alias("negative_distance_rows")
).first()
print(quality)

silver = (df.filter(F.col("pickup_datetime").isNotNull())
            .filter(F.col("dropoff_datetime").isNotNull())
            .filter(F.col("trip_distance").isNull() | (F.col("trip_distance") >= 0))
            .dropDuplicates())

silver_path = silver_root + f"year={year}/month={month}/"
(silver.write.mode("append")
 .partitionBy("pickup_year", "pickup_month")
 .format("parquet")
 .save(silver_path))

print(f"Silver append complete: {silver_path}")
