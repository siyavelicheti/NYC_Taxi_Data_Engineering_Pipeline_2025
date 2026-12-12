# Power BI Dashboard Build Guide

## Connection

Use the Azure Databricks connector in Power BI Desktop, or Partner Connect if enabled in your workspace. Obtain Server Hostname and HTTP Path from the Databricks SQL Warehouse connection details. Authenticate using the method supported by your tenant. Do not paste access tokens into this repository or screenshots.

## Tables / views

- `nyc_taxi.vw_powerbi_monthly`
- `nyc_taxi.vw_powerbi_payment_mix`
- `nyc_taxi.vw_powerbi_pickup_zones`

## Suggested report canvas

**Page 1 — Executive overview**
- KPI cards: Total Trips, Total Revenue, Average Trip Distance, Revenue per Trip.
- Line chart: Trips by Month.
- Column chart: Revenue by Month.
- Slicers: Year, Month.

**Page 2 — Demand & geography**
- Bar chart: Top pickup zones by trip count.
- Matrix: Pickup zone × month.
- Tooltip: trips and revenue.

**Page 3 — Payment analysis**
- Donut chart: Trip count by payment type.
- Stacked column: Revenue by payment type and month.

## Design guidance

Use a clean white canvas, deep navy headings, teal accent, restrained gridlines, consistent currency formatting and clear units. Add a footer with dataset name, last refresh timestamp and report owner. Use the provided theme JSON.
