# NYC Taxi Data Engineering Pipeline — Project Report (2025)

## 1. Project Overview

This project designs and implements a cloud-native, end-to-end data engineering workflow using the 2025 NYC Green Taxi Trip dataset. The target platform is Microsoft Azure, with Azure Data Factory (ADF) for orchestration, Azure Data Lake Storage Gen2 (ADLS Gen2) for layered storage, Azure Databricks and PySpark for transformation, Delta Lake for transactional Gold tables, and Power BI for analytics consumption.

The solution is organized as a repeatable monthly workflow: retrieve source records through the Socrata public API, land raw source data in Bronze, standardize and validate it in Silver, and publish curated Delta tables in Gold. The design demonstrates enterprise patterns including parameterization, pagination, schema enforcement, partitioning, secure identity, auditability and BI serving.

**Execution status:** this report describes the project implementation assets and deployment procedure. Cloud resource creation, a complete January–December 2025 production run, Delta history/rollback execution, and a Power BI report must be completed in the user's Azure/Power BI environment before they can be stated as completed outcomes. Screenshots and run IDs should be added to `docs/evidence/` after execution.

## 2. Objective

Build a cloud-native pipeline that:

1. Ingests monthly NYC Green Taxi trip data dynamically from the NYC Open Data API without manual CSV upload.
2. Stores data in Bronze → Silver → Gold zones in ADLS Gen2.
3. Applies schema enforcement, cleaning, standardization, date parsing and transformations using PySpark.
4. Uses Delta Lake for ACID transactions, inserts, updates, deletes, schema evolution, version history and time travel.
5. Exposes curated Gold data to Power BI through Databricks SQL.

## 3. Tools and Technologies

| Layer | Technology / Service | Responsibility |
|---|---|---|
| Cloud | Microsoft Azure | Cloud infrastructure |
| Orchestration | Azure Data Factory | Parameterized monthly API ingestion |
| Processing | Azure Databricks + PySpark | Distributed ETL and data quality |
| Storage | Azure Data Lake Storage Gen2 | Bronze, Silver and Gold zones |
| Table format | Parquet and Delta Lake | Columnar files and transactional tables |
| Ingestion | NYC Open Data Socrata REST API / HTTP | Dynamic source retrieval |
| Security | Microsoft Entra ID, Service Principal, Managed Identity, RBAC, Key Vault | Authentication and authorization |
| BI | Power BI Desktop + Databricks SQL connector | Analytics and visualization |

## 4. Architecture

### Bronze — raw landing

ADF retrieves source records from the Socrata API using a year/month parameter. The pipeline uses a parameterized URL/query and paginated retrieval, then stores the raw source data in Parquet under a partitioned Bronze path. Bronze is retained as the replay/audit source.

### Silver — cleaned and standardized

Databricks recursively reads nested Bronze monthly Parquet folders. A declared Spark schema is applied where the source contract is known. The notebook standardizes names, parses pickup/drop-off timestamps, derives pickup day/month/year, casts numeric measures, validates required timestamps and non-negative trip distance, and demonstrates splitting a composite field into components. Clean records are written to Silver Parquet in append mode, partitioned by pickup year/month.

### Gold — curated Delta

Silver Parquet is converted to Delta tables in the Gold container. Gold tables support transactional inserts/updates/deletes, schema evolution, history inspection and time travel. A monthly summary table is provided for reporting.

### Security

The intended deployment uses Microsoft Entra ID identities, a service principal or managed identity, storage RBAC/ACLs, and Key Vault for secrets. Access is least-privilege. Credentials are not included in this repository.

## 5. Implementation Steps

### Step 1 — Azure setup

- Create a Resource Group.
- Create an ADLS Gen2 storage account with hierarchical namespace enabled.
- Create `bronze`, `silver`, and `gold` containers.
- Configure storage RBAC/ACLs for the ADF and Databricks identities.

### Step 2 — Data ingestion via ADF

- Configure the HTTP linked service for `https://data.cityofnewyork.us`.
- Use pipeline parameters `year`, `month`, and `datasetId`.
- Construct the monthly query window using pickup timestamp `lpep_pickup_datetime`.
- Zero-pad one-digit months using `formatNumber()` / equivalent expression.
- Use a ForEach over months 1 through 12.
- Configure pagination / continuation handling and retry policy.
- Write the response to partitioned Parquet in Bronze.

The included ADF JSON is a starter template. Validate connector-specific pagination, dataset, sink and expression settings in ADF Studio before publishing.

### Step 3 — Databricks and Silver layer

- Create a Databricks workspace and cluster.
- Configure secure ADLS access with a managed identity or service principal.
- Read nested Bronze Parquet paths recursively.
- Apply the declared schema and normalize column names.
- Parse timestamps and derive `pickup_day`, `pickup_month`, and `pickup_year`.
- Cast passenger, distance and fare columns to numeric types.
- Demonstrate `split()` on the composite `pickup_datetime_parts` helper field in the notebook; production source timestamps are parsed directly rather than artificially split.
- Write Silver Parquet in append mode and partition by year/month.

### Step 4 — Delta Lake and Gold layer

- Create external Delta tables over the Gold storage location.
- Use Databricks SQL for metadata and reporting queries.
- Demonstrate `MERGE` for insert/update, `DELETE`, schema evolution, `DESCRIBE HISTORY`, version-based time travel and restore/rollback examples.
- Retain Delta transaction logs for audit and recovery.

### Step 5 — Power BI integration

- Start from Databricks Partner Connect where available, or configure the Databricks connector in Power BI Desktop.
- Select the Databricks SQL Warehouse and authenticate using the supported organizational authentication method.
- Import or DirectQuery the Gold reporting tables.
- Build the report using the included DAX measures and theme file.

## 6. Key Features Demonstrated

- Parameterized ingestion by year and month.
- Month formatting and automated month-loop pattern.
- API pagination and raw Bronze retention.
- Recursive folder ingestion for nested Parquet paths.
- Schema definition and enforcement with PySpark `StructType`.
- Column standardization, split example and timestamp/date derivation.
- Silver Parquet append write and partitioning.
- Gold Delta tables, ACID operations, schema evolution and time travel.
- Secure identity and RBAC/Key Vault deployment pattern.
- Power BI model, DAX KPI measures and dashboard specification.

## 7. Real-World Concepts Covered

| Concept | Application |
|---|---|
| Medallion Architecture | Bronze raw, Silver cleaned, Gold curated |
| Parquet | Efficient columnar storage for raw/cleaned files |
| Dynamic ADF Pipelines | Parameterized year/month ingestion and ForEach loop |
| Delta Lake | ACID transactions, `MERGE`, history and time travel |
| PySpark | Distributed DataFrame ETL |
| Recursive ingestion | Nested monthly Parquet folders |
| Role-Based Access Control | Managed identity / service principal access |
| Power BI Analytics | Gold Delta tables served through Databricks SQL |

## 8. Output and Results

The intended final deliverables are:

- 12 monthly Bronze partitions for January–December 2025.
- Validated Silver Parquet partitions.
- Gold Delta tables and monthly summary.
- Delta transaction history and time-travel evidence.
- A Power BI report connected to Gold tables.
- ADF pipeline run history and monitoring evidence.

**Do not mark these results as achieved until the pipeline has actually run in Azure.** Record the month-by-month row counts, rejected-row counts, Delta table versions, ADF run IDs and Power BI refresh timestamp in `docs/evidence/RESULTS_TEMPLATE.md`. The local synthetic fixture and unit tests validate code behavior only; they are not evidence of a successful full-year NYC data load.

---

## Appendix A — Source dataset

- Dataset: 2025 Green Taxi Trip Data
- Publisher: NYC Taxi and Limousine Commission / NYC Open Data
- Dataset ID: `nkud-f3se`
- Socrata endpoint: `https://data.cityofnewyork.us/resource/nkud-f3se.json`
- Pickup timestamp: `lpep_pickup_datetime`
- Drop-off timestamp: `lpep_dropoff_datetime`
- Landing page: https://data.cityofnewyork.us/Transportation/2025-Green-Taxi-Trip-Data/nkud-f3se

The source includes trip pickup/drop-off times, TLC zone IDs, distance, fare components, payment type and passenger count. Verify live column metadata before a production run.
