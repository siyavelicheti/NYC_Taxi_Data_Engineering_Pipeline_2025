import argparse, json, os, time
from pathlib import Path
import requests
from datetime import date

BASE = "https://data.cityofnewyork.us/resource"

def window(year, month):
    if not 1 <= month <= 12:
        raise ValueError("month must be 1..12")
    start = date(year, month, 1)
    end = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
    return start.isoformat(), end.isoformat()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    ap.add_argument("--limit", type=int, default=1000, help="Max rows for local smoke test")
    ap.add_argument("--page-size", type=int, default=50000)
    args = ap.parse_args()
    dataset = os.getenv("SOCRATA_DATASET_ID", "nkud-f3se")
    pickup = os.getenv("PICKUP_FIELD", "lpep_pickup_datetime")
    domain = os.getenv("SOCRATA_DOMAIN", "data.cityofnewyork.us")
    start, end = window(args.year, args.month)
    endpoint = f"https://{domain}/resource/{dataset}.json"
    headers = {"X-App-Token": os.getenv("SOCRATA_APP_TOKEN", "")}
    headers = {k:v for k,v in headers.items() if v}
    out = Path("data/bronze") / f"year={args.year}" / f"month={args.month:02d}" / "records.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    total, offset = 0, 0
    with out.open("w", encoding="utf-8") as f:
        while total < args.limit:
            n = min(args.page_size, args.limit-total)
            params = {"$where": f"{pickup} >= '{start}T00:00:00' AND {pickup} < '{end}T00:00:00'",
                      "$order": pickup, "$limit": n, "$offset": offset}
            r = requests.get(endpoint, params=params, headers=headers, timeout=90)
            r.raise_for_status()
            rows = r.json()
            if not rows: break
            for row in rows:
                f.write(json.dumps(row) + "\n")
            total += len(rows); offset += len(rows)
            if len(rows) < n: break
            time.sleep(0.1)
    print(f"Smoke-test rows={total}; output={out}; configured_limit={args.limit}")
    print("For full monthly production ingestion, use the ADF pagination pipeline.")

if __name__ == "__main__":
    main()
