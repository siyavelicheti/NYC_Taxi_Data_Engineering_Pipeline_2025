# NYC Taxi Data Engineering Pipeline — Project 2025

**Azure Data Factory · ADLS Gen2 · Azure Databricks · PySpark · Delta Lake · Power BI**

<p align="center">
  <img src="https://img.shields.io/badge/Azure-Cloud%20Pipeline-0078D4?logo=microsoftazure&logoColor=white">
  <img src="https://img.shields.io/badge/PySpark-Transformations-E25A1C?logo=apachespark&logoColor=white">
  <img src="https://img.shields.io/badge/Delta%20Lake-ACID%20%7C%20Time%20Travel-00A1E0">
  <img src="https://img.shields.io/badge/Power%20BI-Analytics-F2C811?logo=powerbi&logoColor=black">
</p>

## Project overview

This repository provides an end-to-end reference implementation for dynamically ingesting NYC 2025 Green Taxi trip records, storing data in a Bronze → Silver → Gold medallion architecture, transforming it with PySpark, managing curated tables with Delta Lake, and serving analytics to Power BI.

**Important delivery status:** the repository contains implementation code, notebooks, SQL, ADF starter templates, Power BI assets, test fixtures and a complete project report. Azure resources must be provisioned and configured in your subscription. No cloud deployment, production schedule, 12-month run, Partner Connect session, or finished `.pbix` file is claimed as already completed. Run the acceptance checklist and attach your own execution screenshots after deployment.

## Architecture

```mermaid
flowchart LR
  A[NYC Open Data Socrata API] --> B[Azure Data Factory]
  B --> C[(ADLS Gen2 Bronze<br/>Raw Parquet)]
  C --> D[Azure Databricks<br/>PySpark]
  D --> E[(ADLS Gen2 Silver<br/>Clean Parquet)]
  E --> F[(ADLS Gen2 Gold<br/>Delta Tables)]
  F --> G[Databricks SQL Warehouse]
  G --> H[Power BI Desktop]
  I[Managed Identity / Service Principal<br/>RBAC + Key Vault] -. secure access .-> B
  I -. secure access .-> D
```

## Requirement coverage

The project report contains a line-by-line traceability matrix for all eight sections of the supplied brief. The implementation is organized to cover:

- Parameterized API ingestion by year/month, with zero-padded months and a Jan–Dec loop.
- Bronze raw landing, Silver schema enforcement/cleaning, Gold Delta tables.
- Recursive reads for nested monthly Parquet paths.
- PySpark timestamp parsing, column standardization, split-column example, and date derivation.
- Delta `MERGE`, updates, deletes, schema evolution, history and time travel examples.
- ADF HTTP linked-service and pipeline templates.
- Service-principal / managed-identity security guidance with Key Vault; no credentials are committed.
- Power BI model measures, report layout and Databricks SQL connection guidance.

## Data source

Dataset: [2025 Green Taxi Trip Data — NYC Open Data](https://data.cityofnewyork.us/Transportation/2025-Green-Taxi-Trip-Data/nkud-f3se)

- Socrata dataset ID: `nkud-f3se`
- API endpoint: `https://data.cityofnewyork.us/resource/nkud-f3se.json`
- Pickup field: `lpep_pickup_datetime`
- Drop-off field: `lpep_dropoff_datetime`

The source catalog describes trip timestamps, TLC pickup/drop-off zone IDs, distance, fare components, payment and passenger-count fields. Verify the current catalog schema before a production run.

## Repository layout

```text
.
├── adf/                 # ADF HTTP linked service and parameterized pipeline templates
├── config/              # Environment variable example and schema contract
├── data/sample/         # Small synthetic test fixture (not NYC source data)
├── docs/                # Full project report, traceability and deployment runbook
├── notebooks/           # Databricks Bronze→Silver and Silver→Gold notebooks
├── powerbi/             # DAX measures, theme and dashboard build guide
├── scripts/             # Local API ingestion helper
├── sql/                 # Delta DDL, MERGE, history and serving queries
└── tests/               # Offline unit tests
```

## Azure deployment sequence

1. Create an Azure Resource Group and ADLS Gen2 storage account with hierarchical namespace enabled.
2. Create `bronze`, `silver`, and `gold` containers.
3. Configure ADF HTTP linked service to the Socrata API. Import and validate the pipeline template in ADF Studio.
4. Configure managed identity or service principal access to ADLS using RBAC/ACLs. Store secrets in Key Vault; never hard-code them.
5. Create an Azure Databricks workspace and cluster. Configure secure access to ADLS.
6. Import and run the notebooks in order. Validate each month and layer before scheduling.
7. Create a Databricks SQL Warehouse and expose Gold tables.
8. Connect Power BI Desktop using the Databricks connector / Partner Connect flow supported by your workspace.
9. Run all 12 months for 2025, reconcile counts and quality metrics, and save evidence screenshots.

See [Deployment Runbook](docs/DEPLOYMENT_RUNBOOK.md) and [Project Report](docs/PROJECT_REPORT.md).

## Local API smoke test

Python 3.10+:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python scripts/ingest_socrata.py --year 2025 --month 1 --limit 1000
```

This downloads at most the requested test limit into a local Bronze JSONL file. It is a smoke test, not a full-month / full-year completion claim. For cloud-scale ingestion, use the ADF pipeline and its pagination settings.

## Test

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Security and responsible use

Do not commit `.env`, storage keys, service-principal secrets, access tokens, or downloaded personal/sensitive data. Use least-privilege RBAC, managed identity where possible, Key Vault-backed secrets, TLS and private networking where appropriate.

## License

MIT. Dataset rights and attribution remain subject to NYC Open Data / TLC terms; consult the dataset landing page.
