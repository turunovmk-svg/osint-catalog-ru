#!/usr/bin/env python3
"""Export a deterministic CSV review queue for catalog quality gaps; no network access."""
import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "tools.json"
sys.path.insert(0, str(ROOT / "scripts"))
from audit_catalog import analyze  # noqa: E402

FIELDS = [
    "id", "nameRu", "nameEn", "url", "categoryRu", "status", "checked",
    "opsec", "pricing", "issue", "descriptionRuSpecific", "sourceUrl",
]

def build_review_rows(records):
    metrics = analyze(records)
    duplicate_ids = {id(record) for record in metrics["duplicate_specific_description"]}
    rows = []
    for record in records:
        issues = []
        if not str(record.get("checked") or "").strip():
            issues.append("missing_checked_date")
        if not str(record.get("opsecNote") or "").strip():
            issues.append("missing_opsec_note")
        if str(record.get("opsec") or "").casefold() == "unknown":
            issues.append("unknown_opsec")
        if str(record.get("pricing") or "").casefold() == "unknown":
            issues.append("unknown_pricing")
        if not str(record.get("sourceUrl") or "").strip():
            issues.append("missing_source_url")
        if not str(record.get("purposeRu") or "").strip():
            issues.append("missing_russian_purpose")
        if not str(record.get("descriptionRuSpecific") or "").strip():
            issues.append("missing_specific_russian_description")
        if id(record) in duplicate_ids:
            issues.append("duplicate_specific_description")
        for issue in issues:
            rows.append({
                "id": record.get("id", ""),
                "nameRu": record.get("nameRu", ""),
                "nameEn": record.get("nameEn", ""),
                "url": record.get("url", ""),
                "categoryRu": record.get("categoryRu", ""),
                "status": record.get("status", ""),
                "checked": record.get("checked", ""),
                "opsec": record.get("opsec", ""),
                "pricing": record.get("pricing", ""),
                "issue": issue,
                "descriptionRuSpecific": record.get("descriptionRuSpecific", ""),
                "sourceUrl": record.get("sourceUrl", ""),
            })
    return sorted(rows, key=lambda row: (row["issue"], row["id"], row["url"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DATA_FILE, help="catalog JSON path")
    parser.add_argument("--output", type=Path, default=ROOT / "reports" / "catalog-review-queue.csv",
                        help="CSV output path (default: reports/catalog-review-queue.csv)")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        records = data["tools"]
        if not isinstance(records, list) or not all(isinstance(record, dict) for record in records):
            raise ValueError("tools must be a list of objects")
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(f"ERROR: cannot read catalog: {exc}", file=sys.stderr)
        return 2
    rows = build_review_rows(records)
    try:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
    except OSError as exc:
        print(f"ERROR: cannot write review queue: {exc}", file=sys.stderr)
        return 2
    counts = {}
    for row in rows:
        counts[row["issue"]] = counts.get(row["issue"], 0) + 1
    print(f"Review queue exported: {len(rows)} issue rows for {len(set(row['id'] for row in rows))} records.")
    for issue, count in sorted(counts.items()):
        print(f"  {issue}: {count}")
    print(f"Output: {args.output}")
    print("No external URLs were requested or checked.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
