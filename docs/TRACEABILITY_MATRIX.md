# Requirement Traceability Matrix

This matrix maps every major line of the supplied project brief to the repository implementation/evidence.

| Brief requirement | Repository artifact | Verification / deployment evidence |
|---|---|---|
| Azure cloud project | `docs/DEPLOYMENT_RUNBOOK.md` | Azure resource group screenshot |
| ADF orchestration | `adf/pipeline_nyc_taxi_monthly.json` | ADF pipeline canvas and run ID |
| Databricks PySpark | `notebooks/01_bronze_to_silver.py`, `02_silver_to_gold_delta.py` | Notebook run screenshots |
| ADLS Gen2 | Runbook and notebook paths | Containers and partition paths |
| Dynamic monthly API ingestion | ADF pipeline template; `scripts/ingest_socrata.py` | Jan–Dec run matrix |
| No manual upload | HTTP source configuration | ADF source activity execution |
| Bronze → Silver → Gold | Notebooks and architecture | Layer row-count reconciliation |
| Bronze raw Parquet | ADF template / Bronze notebook | Parquet files in Bronze |
| Recursive nested folder read | `recursiveFileLookup=true` in notebook 01 | Spark input path screenshot |
| StructType schema | Notebook 01 | Printed schema |
| Column renaming | Notebook 01 | Silver schema |
| Composite split example | Notebook 01 | Derived split columns |
| Date parsing and day/month/year | Notebook 01 | Silver date columns |
| Silver Parquet append mode | Notebook 01 | Silver write mode and output |
| Gold external Delta tables | Notebook 02 and SQL DDL | Delta table metadata |
| Insert/update/delete | `sql/02_delta_operations.sql` | Delta operation results |
| Schema evolution | SQL operations | Added-column schema result |
| Time travel | SQL operations | Historical query output |
| Rollback/audit via Delta log | SQL operations | `DESCRIBE HISTORY` and restore evidence |
| Service Principal / Managed Identity | Runbook | Identity and RBAC screenshots |
| RBAC | Runbook | Role assignment / ACL evidence |
| Power BI integration | `powerbi/` | Connected PBIX and refresh screenshot |
| 12 months processed | Results template | Twelve monthly ADF run IDs and counts |

**Status key:** source code/template provided ≠ Azure deployment completed. Every cloud evidence item must be captured after execution in the target subscription.
