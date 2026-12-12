import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def test_source_dataset_configuration():
    cfg = json.loads((ROOT / "config/source_schema.json").read_text())
    assert cfg["dataset_id"] == "nkud-f3se"
    assert cfg["pickup_field"] == "lpep_pickup_datetime"

def test_adf_pipeline_has_month_loop():
    p = json.loads((ROOT / "adf/pipeline_nyc_taxi_monthly.json").read_text())
    acts = p["properties"]["activities"]
    assert acts[0]["type"] == "ForEach"
    assert "months" in p["properties"]["parameters"]

def test_traceability_and_report_cover_eight_sections():
    report = (ROOT / "PROJECT_REPORT.md").read_text()
    matrix = (ROOT / "docs/TRACEABILITY_MATRIX.md").read_text()
    for heading in ["## 1. Project Overview", "## 2. Objective", "## 3. Tools and Technologies",
                    "## 4. Architecture", "## 5. Implementation Steps",
                    "## 6. Key Features Demonstrated", "## 7. Real-World Concepts Covered",
                    "## 8. Output and Results"]:
        assert heading in report
    assert "Requirement Traceability Matrix" in matrix

def test_delta_features_documented():
    sql = (ROOT / "sql/02_delta_operations.sql").read_text().upper()
    for term in ["MERGE INTO", "DELETE FROM", "DESCRIBE HISTORY", "VERSION AS OF", "RESTORE TABLE"]:
        assert term in sql
