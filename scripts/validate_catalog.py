#!/usr/bin/env python3
"""Validate catalog JSON, identifiers, required fields, and safe external URLs."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "tools.json"
REQUIRED = ("id", "nameRu", "nameEn", "category", "description", "purpose", "type", "url", "registration", "install", "checked")
ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]*$")

def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)

def main():
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read valid JSON from {DATA_FILE}: {exc}")
    if not isinstance(data, dict) or not isinstance(data.get("tools"), list):
        fail("root JSON object must contain a tools array")
    ids = set()
    for index, tool in enumerate(data["tools"], 1):
        if not isinstance(tool, dict):
            fail(f"tools[{index}] must be an object")
        missing = [key for key in REQUIRED if key not in tool]
        if missing:
            fail(f"tools[{index}] missing fields: {', '.join(missing)}")
        identifier = tool["id"]
        if not isinstance(identifier, str) or not ID_RE.fullmatch(identifier):
            fail(f"tools[{index}] has invalid id: {identifier!r}")
        if identifier in ids:
            fail(f"duplicate id: {identifier}")
        ids.add(identifier)
        if not isinstance(tool["nameRu"], str) or not tool["nameRu"].strip():
            fail(f"{identifier}: nameRu must not be empty")
        parsed = urlparse(str(tool["url"]))
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            fail(f"{identifier}: url must be an absolute HTTP(S) URL")
        if not isinstance(tool["registration"], bool) or not isinstance(tool["install"], bool):
            fail(f"{identifier}: registration and install must be booleans")
    print(f"Catalog validation passed: {len(ids)} records; unique IDs; required fields and HTTP(S) URLs valid.")

if __name__ == "__main__":
    main()
