# Databricks notebook source
dbutils.widgets.text("storage_account", "YOUR_STORAGE_ACCOUNT")
dbutils.widgets.text("silver_container", "silver")
dbutils.widgets.text("gold_container", "gold")
dbutils.widgets.text("catalog", "hive_metastore")
dbutils.widgets.text("database", "nyc_taxi")

storage = dbutils.widgets.get("storage_account")
silver_container = dbutils.widgets.get("silver_container")
gold_container = dbutils.widgets.get("gold_container")
database = dbutils.widgets.get("database")

silver_root = f"abfss://{silver_container}@{storage}.dfs.core.windows.net/"
gold_root = f"abfss://{gold_container}@{storage}.dfs.core.windows.net/"

from pyspark.sql import functions as F
spark.sql(f"CREATE DATABASE IF NOT EXISTS {database}")

silver = spark.read.format("parquet").option("recursiveFileLookup", "true").load(silver_root)
silver = silver.dropDuplicates()

# Curated trip-level Delta table.
trips_path = gold_root + "delta/trips"
(silver.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(trips_path))
spark.sql(f"""
CREATE TABLE IF NOT EXISTS {database}.green_taxi_trips
USING DELTA LOCATION '{trips_path}'
""")

# Monthly Gold aggregate for BI.
monthly = (silver.groupBy("pickup_year", "pickup_month")
    .agg(F.count("*").alias("trip_count"),
         F.sum("total_amount").alias("total_revenue"),
         F.avg("trip_distance").alias("avg_distance"),
         F.avg("trip_duration_minutes").alias("avg_trip_duration_minutes")))
summary_path = gold_root + "delta/monthly_summary"
(monthly.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(summary_path))
spark.sql(f"""
CREATE TABLE IF NOT EXISTS {database}.monthly_summary
USING DELTA LOCATION '{summary_path}'
""")

display(monthly.orderBy("pickup_year", "pickup_month"))
