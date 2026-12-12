CREATE DATABASE IF NOT EXISTS nyc_taxi;

-- Run after notebook 02 writes Delta files to the configured Gold paths.
CREATE TABLE IF NOT EXISTS nyc_taxi.green_taxi_trips
USING DELTA
LOCATION 'abfss://gold@YOUR_STORAGE_ACCOUNT.dfs.core.windows.net/delta/trips';

CREATE TABLE IF NOT EXISTS nyc_taxi.monthly_summary
USING DELTA
LOCATION 'abfss://gold@YOUR_STORAGE_ACCOUNT.dfs.core.windows.net/delta/monthly_summary';
