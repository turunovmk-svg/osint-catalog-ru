#!/usr/bin/env python3
"""Validate catalog URL syntax only; never makes network requests."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "tools.json"
BAD_PERCENT = re.compile(r"%(?![0-9A-Fa-f]{2})")
ILLEGAL_URI_CHARS = re.compile(r'[\s<>"{}|\\^\x60\x00-\x20\x7f]')

def validate_url(value):
    errors = []
    if not isinstance(value, str) or not value:
        return ["empty or non-string URL"]
    if ILLEGAL_URI_CHARS.search(value):
        errors.append("contains whitespace, control, or unescaped URI-reserved characters")
    if BAD_PERCENT.search(value):
        errors.append("contains malformed percent-escape (expected %HH)")
    try:
        parsed = urlsplit(value)
        if parsed.scheme.lower() not in ("http", "https"):
            errors.append("scheme must be http or https")
        if not parsed.netloc or not parsed.hostname:
            errors.append("missing hostname")
        if parsed.username is not None or parsed.password is not None:
            errors.append("embedded credentials are not allowed")
        if parsed.hostname:
            try:
                parsed.hostname.encode("idna")
            except UnicodeError:
                errors.append("hostname is not valid IDNA")
            host = parsed.hostname.rstrip(".")
            if len(host) > 253:
                errors.append("hostname exceeds 253 characters")
            labels = host.split(".")
            if any(not label or len(label) > 63 or label.startswith("-") or label.endswith("-") for label in labels):
                errors.append("hostname contains an invalid DNS label")
        try:
            port = parsed.port
            if port is not None and not (1 <= port <= 65535):
                errors.append("port is outside 1..65535")
        except ValueError:
            errors.append("port is not a valid integer in 1..65535")
    except ValueError as exc:
        errors.append("cannot parse URL: " + str(exc))
    return errors

def main():
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        records = data["tools"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print("ERROR: cannot read catalog: " + str(exc), file=sys.stderr)
        return 2
    first_by_url = {}
    for record in records:
        url = str(record.get("url", "")).strip()
        first_by_url.setdefault(url, record.get("id", "?"))
    issues = []
    for url, record_id in sorted(first_by_url.items()):
        for error in validate_url(url):
            issues.append((record_id, url, error))
    print(f"Checked URL syntax for {len(first_by_url)} unique URLs across {len(records)} records; no network requests were made.")
    if issues:
        print(f"Found {len(issues)} URL syntax issue(s):")
        for record_id, url, error in issues:
            print(f"- {record_id}: {error}: {url}")
        return 1
    print("URL syntax validation passed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
