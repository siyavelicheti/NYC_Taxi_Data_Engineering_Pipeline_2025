CREATE OR REPLACE VIEW nyc_taxi.vw_powerbi_monthly AS
SELECT pickup_year, pickup_month, trip_count, total_revenue,
       avg_distance, avg_trip_duration_minutes
FROM nyc_taxi.monthly_summary;

CREATE OR REPLACE VIEW nyc_taxi.vw_powerbi_payment_mix AS
SELECT pickup_year, pickup_month, payment_type,
       COUNT(*) AS trip_count,
       SUM(total_amount) AS total_revenue
FROM nyc_taxi.green_taxi_trips
GROUP BY pickup_year, pickup_month, payment_type;

CREATE OR REPLACE VIEW nyc_taxi.vw_powerbi_pickup_zones AS
SELECT pickup_year, pickup_month, pickup_location_id,
       COUNT(*) AS trip_count,
       SUM(total_amount) AS total_revenue
FROM nyc_taxi.green_taxi_trips
GROUP BY pickup_year, pickup_month, pickup_location_id;
