# Azure Deployment Runbook

## Prerequisites

- Azure subscription and permission to create Resource Groups, Storage Accounts, Data Factory and Databricks.
- Current NYC Open Data Socrata dataset metadata.
- A Microsoft Entra ID identity for each service.
- Key Vault for secrets if a service principal secret is required.

## 1. ADLS Gen2

1. Create a Resource Group.
2. Create a StorageV2 account with hierarchical namespace enabled.
3. Create containers: `bronze`, `silver`, `gold`.
4. Grant the ADF managed identity write access to Bronze.
5. Grant the Databricks identity read access to Bronze and write access to Silver/Gold.
6. Apply path ACLs with least privilege.

## 2. ADF

1. Import `adf/linkedService_http_socrata.json` and `adf/pipeline_nyc_taxi_monthly.json` as starter artifacts.
2. Configure the HTTP linked service base URL.
3. Configure the ADLS Gen2 linked service and Parquet sink datasets in ADF Studio.
4. Set `datasetId=nkud-f3se`, `year=2025`, and the required month list.
5. Validate the Socrata `$where` expression and pagination/continuation behavior against the selected source schema.
6. Run one month with a low page limit first.
7. Validate raw row count and file output before scheduling the year.

**Important:** ADF JSON exports can require factory-specific linked-service references and connector-specific pagination settings. Treat the included JSON as an importable design starter, not a fully validated deployed factory.

## 3. Databricks

1. Create workspace and compute.
2. Configure ADLS access through Access Connector / managed identity where supported; otherwise use a service principal with a Key Vault-backed secret.
3. Import `notebooks/01_bronze_to_silver.py` and `notebooks/02_silver_to_gold_delta.py`.
4. Set storage account and container widgets.
5. Run notebook 01 for one month; inspect schema and quality counts.
6. Run notebook 02; inspect Gold Delta tables and transaction history.
7. Expand to the remaining months after validation.

## 4. Power BI

1. Start Partner Connect from Databricks if enabled, or use Power BI Desktop's Azure Databricks connector.
2. Select SQL Warehouse host and HTTP path from the Databricks connection details.
3. Authenticate using your organization's supported Entra ID / OAuth method.
4. Import `powerbi/Taxi_Analytics_Theme.json`.
5. Create measures from `powerbi/Measures.dax`.
6. Build visuals according to `powerbi/DASHBOARD_GUIDE.md`.

## 5. Evidence to capture

Save screenshots under `docs/evidence/`:
- ADF pipeline canvas with parameters and ForEach.
- Successful ADF monthly pipeline run.
- ADLS Bronze/Silver/Gold folder paths.
- Databricks schema and transformation output.
- Gold Delta table and `DESCRIBE HISTORY`.
- A time-travel query and rollback/restore demonstration.
- Power BI report connected to Gold.

Never include tokens, passwords, connection secrets, or access tokens in screenshots.
