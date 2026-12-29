#!/usr/bin/env python3
"""Check consistency between app selectors and HTML IDs, and offline shell assets."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
html = (ROOT / "index.html").read_text(encoding="utf-8")
app = (ROOT / "app.js").read_text(encoding="utf-8")
worker = (ROOT / "service-worker.js").read_text(encoding="utf-8")
html_ids = set(re.findall(r'\bid=["\']([^"\']+)["\']', html))
app_ids = set(re.findall(r'\$\("#([A-Za-z][\w-]*)"\)', app))
missing = sorted(app_ids - html_ids)
if missing:
    sys.exit("ERROR: app.js selectors absent from index.html: " + ", ".join(missing))
match = re.search(r'const APP_SHELL = \[(.*?)\];', worker, re.S)
if not match:
    sys.exit("ERROR: service worker APP_SHELL missing")
assets = re.findall(r'["\']([^"\']+)["\']', match.group(1))
for asset in assets:
    if asset.startswith(("http://", "https://", "/")) or ".." in Path(asset).parts:
        sys.exit("ERROR: unsafe APP_SHELL path: " + asset)
    relative = asset.removeprefix("./")
    target = ROOT / ("index.html" if relative in ("", ".") else relative)
    if not target.is_file():
        sys.exit("ERROR: APP_SHELL asset missing: " + asset)
if not re.search(r'const CACHE_NAME = ["\']osint-catalog-ru-v\d+["\']', worker):
    sys.exit("ERROR: explicit versioned cache name missing")
if 'fetch("data/tools.json")' not in app or "FAVORITES_KEY" not in app:
    sys.exit("ERROR: catalog loading or favorites persistence contract missing")
print(f"Web contract checks passed: {len(app_ids)} DOM selectors, {len(assets)} offline assets.")
