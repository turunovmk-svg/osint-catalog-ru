#!/usr/bin/env python3
"""Validate normalized OSINT catalog field contracts without network access."""
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "tools.json"
ALLOWED_MARKERS = {"T", "D", "R", "M"}
ALLOWED_STATUS = {"live", "unconfirmed", "degraded", "down", "defunct"}
ALLOWED_OPSEC = {"active", "passive", "unknown"}
ALLOWED_PRICING = {"free", "freemium", "paid", "unknown", "free/freemium"}
TEXT_FIELDS = (
    "id", "nameRu", "nameEn", "category", "categoryRu", "categoryEn",
    "description", "descriptionRu", "descriptionRuSpecific", "purpose",
    "purposeRu", "bestFor", "input", "output", "type", "url", "opsecNote",
    "status", "checked", "source", "sourceUrl", "importedOn",
)
BOOLEAN_FIELDS = ("registration", "install", "localInstall", "googleDork", "editUrl", "deprecated")


def validate_record(record, index=1):
    """Return all contract violations for one record; never performs I/O."""
    errors = []
    ident = record.get("id", f"tools[{index}]")
    def error(message):
        errors.append(f"{ident}: {message}")

    for field in TEXT_FIELDS:
        if not isinstance(record.get(field), str):
            error(f"{field} must be a string")
    for field in ("id", "nameRu", "nameEn", "category", "url", "source", "status"):
        if isinstance(record.get(field), str) and not record[field].strip():
            error(f"{field} must not be empty")

    for field in BOOLEAN_FIELDS:
        if not isinstance(record.get(field), bool):
            error(f"{field} must be a boolean")

    for field in ("categoryPath", "categoryPathRu"):
        value = record.get(field)
        if not isinstance(value, list) or not value or any(
            not isinstance(item, str) or not item.strip() for item in value
        ):
            error(f"{field} must be a non-empty list of non-empty strings")
    source_path, localized_path = record.get("categoryPath"), record.get("categoryPathRu")
    if isinstance(source_path, list) and isinstance(localized_path, list) and len(source_path) != len(localized_path):
        error("categoryPath and categoryPathRu must have equal lengths")

    markers = record.get("markers")
    if not isinstance(markers, list):
        error("markers must be a list")
    else:
        if any(not isinstance(marker, str) or marker not in ALLOWED_MARKERS for marker in markers):
            error("markers may contain only T, D, R, M")
        if len(markers) != len(set(markers)):
            error("markers must not contain duplicates")

    opsec = record.get("opsec")
    if not isinstance(opsec, str) or opsec.casefold() not in ALLOWED_OPSEC:
        error("opsec must be active, passive, or unknown")
    if record.get("status") not in ALLOWED_STATUS:
        error("status must be live, unconfirmed, degraded, down, or defunct")
    if record.get("pricing") not in ALLOWED_PRICING:
        error("pricing must use a documented catalog value")

    checked = record.get("checked")
    if not isinstance(checked, str):
        error("checked must be an ISO date string or empty")
    elif checked:
        try:
            if date.fromisoformat(checked).isoformat() != checked:
                raise ValueError
        except ValueError:
            error("checked must use YYYY-MM-DD or be empty")

    imported_on = record.get("importedOn")
    if isinstance(imported_on, str) and imported_on:
        try:
            if date.fromisoformat(imported_on).isoformat() != imported_on:
                raise ValueError
        except ValueError:
            error("importedOn must use YYYY-MM-DD")
    if isinstance(record.get("descriptionRuSpecific"), str):
        if record["descriptionRuSpecific"].strip() and not re.search(r"[А-Яа-яЁё]", record["descriptionRuSpecific"]):
            error("descriptionRuSpecific must contain Russian text when populated")
    return errors


def validate_catalog(data):
    """Return all catalog contract violations."""
    errors = []
    if not isinstance(data, dict) or not isinstance(data.get("tools"), list):
        return ["root must be an object containing a tools list"]
    records = data["tools"]
    if not records:
        return ["tools list must not be empty"]
    for index, record in enumerate(records, 1):
        if not isinstance(record, dict):
            errors.append(f"tools[{index}] must be an object")
            continue
        errors.extend(validate_record(record, index))
    metadata = data.get("metadata")
    if not isinstance(metadata, dict):
        errors.append("metadata must be an object")
    else:
        if metadata.get("count") != len(records):
            errors.append(f"metadata.count must equal {len(records)}")
        declared = metadata.get("specificRussianDescriptionCount")
        actual = sum(bool(str(record.get("descriptionRuSpecific") or "").strip())
                     for record in records if isinstance(record, dict))
        if declared != actual:
            errors.append(f"metadata.specificRussianDescriptionCount must equal {actual}")
        duplicate_urls = len(records) - len({
            record.get("url") for record in records if isinstance(record, dict)
        })
        if metadata.get("duplicateUrls") != duplicate_urls:
            errors.append(f"metadata.duplicateUrls must equal {duplicate_urls}")
    return errors


def main():
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read catalog JSON: {exc}", file=sys.stderr)
        return 1
    errors = validate_catalog(data)
    if errors:
        for item in errors:
            print(f"ERROR: {item}", file=sys.stderr)
        print(f"Catalog data contract failed: {len(errors)} issue(s).", file=sys.stderr)
        return 1
    print(f"Catalog data contract passed: {len(data['tools'])} records; field types, enums, dates, and metadata are consistent.")
    print("No network requests were made.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
