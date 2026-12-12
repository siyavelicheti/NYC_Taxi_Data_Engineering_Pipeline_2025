-- INSERT / UPDATE with Delta MERGE (use a staging view/table containing the same schema).
MERGE INTO nyc_taxi.green_taxi_trips AS target
USING nyc_taxi.green_taxi_trips_staging AS source
ON target.vendorid = source.vendorid
AND target.pickup_datetime = source.pickup_datetime
AND target.dropoff_datetime = source.dropoff_datetime
AND target.pulocationid = source.pulocationid
AND target.dolocationid = source.dolocationid
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

-- DELETE demonstration: narrow the predicate to a test record / test partition.
DELETE FROM nyc_taxi.green_taxi_trips
WHERE pickup_year = 2099;

-- Schema evolution example (add a nullable column).
ALTER TABLE nyc_taxi.green_taxi_trips
ADD COLUMNS (pipeline_audit_tag STRING);

-- Transaction log / audit history.
DESCRIBE HISTORY nyc_taxi.green_taxi_trips;

-- Time travel by version (replace 0 with a version available in DESCRIBE HISTORY).
SELECT COUNT(*) FROM nyc_taxi.green_taxi_trips VERSION AS OF 0;

-- Restore/rollback demonstration (choose a known-good version from history).
-- RESTORE TABLE nyc_taxi.green_taxi_trips TO VERSION AS OF 0;
