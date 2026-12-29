#!/usr/bin/env python3
"""Flatten OSINT Framework public arf.json into the catalog schema.
Preserves source facts; does not translate descriptions or verify URLs.
By default writes data/tools.generated.json and leaves the demo catalog untouched.
"""
import argparse, hashlib, json, urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_URL = "https://raw.githubusercontent.com/lockfale/OSINT-Framework/master/public/arf.json"

def stable_id(url, categories, name):
    basis = (url.strip().lower() + "|" + "/".join(categories) + "|" + name).encode("utf-8")
    slug = "".join(ch.lower() if ch.isalnum() else "-" for ch in name).strip("-")
    slug = "-".join(part for part in slug.split("-") if part)[:42] or "tool"
    return slug + "-" + hashlib.sha256(basis).hexdigest()[:10]

def flatten(node, categories, result, source_url):
    name = str(node.get("name") or "").strip()
    kind = node.get("type")
    if kind == "folder":
        next_categories = categories + ([name] if name and name != "OSINT Framework" else [])
        for child in node.get("children", []) or []:
            if isinstance(child, dict):
                flatten(child, next_categories, result, source_url)
        return
    if kind != "url" or not node.get("url"):
        return
    url = str(node["url"]).strip()
    if not url.startswith(("https://", "http://")):
        return
    markers = []
    if node.get("localInstall"): markers.append("T")
    if node.get("googleDork"): markers.append("D")
    if node.get("registration"): markers.append("R")
    if node.get("editUrl"): markers.append("M")
    result.append({
        "id": stable_id(url, categories, name),
        "nameRu": name, "nameEn": name,
        "category": categories[-1] if categories else "Без категории",
        "categoryPath": categories,
        "description": str(node.get("description") or ""),
        "descriptionRu": "",
        "purpose": str(node.get("bestFor") or ""),
        "bestFor": str(node.get("bestFor") or ""),
        "input": str(node.get("input") or ""), "output": str(node.get("output") or ""),
        "type": "web", "url": url,
        "registration": bool(node.get("registration")),
        "install": bool(node.get("localInstall")),
        "localInstall": bool(node.get("localInstall")),
        "googleDork": bool(node.get("googleDork")), "editUrl": bool(node.get("editUrl")),
        "markers": markers, "pricing": str(node.get("pricing") or "unknown"),
        "opsec": str(node.get("opsec") or "unknown"),
        "opsecNote": str(node.get("opsecNote") or ""),
        "status": str(node.get("status") or "unconfirmed"),
        "deprecated": bool(node.get("deprecated")),
        "checked": "", "source": "upstream", "sourceUrl": source_url,
        "importedOn": date.today().isoformat()
    })

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=DEFAULT_URL, help="URL to upstream arf.json")
    parser.add_argument("--output", default="data/tools.generated.json", help="Output path; default preserves demo data")
    args = parser.parse_args()
    request = urllib.request.Request(args.url, headers={"User-Agent": "osint-catalog-ru-importer/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        source = json.load(response)
    records = []
    flatten(source, [], records, args.url)
    if not records:
        raise SystemExit("No URL records found; upstream schema may have changed.")
    ids = [record["id"] for record in records]
    if len(ids) != len(set(ids)):
        raise SystemExit("Generated duplicate IDs; refusing to write output.")
    output = Path(args.output)
    if not output.is_absolute():
        output = ROOT / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({
        "metadata": {"source": "OSINT Framework", "sourceUrl": args.url,
                     "importedOn": date.today().isoformat(), "count": len(records),
                     "translationStatus": "not translated; original descriptions retained"},
        "tools": records
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Imported {len(records)} URL records into {output}")
    print("Descriptions were not translated and links were not checked; review before replacing the demo catalog.")

if __name__ == "__main__":
    main()
