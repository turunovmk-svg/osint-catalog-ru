#!/usr/bin/env python3
"""Report measurable translation and data-quality coverage for the OSINT catalog."""
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "tools.json"


def main():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    records = data["tools"]
    categories = {}
    for record in records:
        source_path = record.get("categoryPath") or [record.get("categoryEn") or record.get("category", "")]
        translated_path = record.get("categoryPathRu") or []
        for index, source_label in enumerate(source_path):
            if not source_label:
                continue
            translated_label = translated_path[index] if index < len(translated_path) else ""
            categories.setdefault(source_label, []).append(bool(translated_label and translated_label.strip() and translated_label != source_label))

    ids = [record.get("id") for record in records]
    urls = [record.get("url", "") for record in records]
    duplicate_urls = len(urls) - len(set(urls))
    non_https = sorted({url for url in urls if urlparse(url).scheme == "http"})
    missing_ru_explanation = sum(not str(record.get("descriptionRu") or "").strip() for record in records)
    specific_ru_description = sum(bool(str(record.get("descriptionRuSpecific") or "").strip()) for record in records)
    specific_ru_names = sorted({str(record.get("nameEn") or record.get("nameRu") or "").strip() for record in records if str(record.get("descriptionRuSpecific") or "").strip()})
    source_description_present = sum(bool(str(record.get("description") or "").strip()) for record in records)
    english_description = sum(bool(re.search(r"[A-Za-z]{3,}", str(record.get("description") or ""))) for record in records)
    specific_ru_description = sum(bool(str(record.get("descriptionRuSpecific") or "").strip()) for record in records)
    weak_specific_description = sum(
        bool(str(record.get("descriptionRuSpecific") or "").strip())
        and str(record.get("descriptionRuSpecific") or "").strip() == str(record.get("descriptionRu") or "").strip()
        for record in records
    )
    same_ru_purpose = sum(
        bool(record.get("descriptionRu")) and record.get("descriptionRu") == record.get("purposeRu")
        for record in records
    )
    unique_categories = len(categories)
    translated_categories = sum(any(occurrences) for occurrences in categories.values())
    print("OSINT CATALOG QUALITY AUDIT")
    print(f"Records: {len(records)}")
    print(f"Unique category labels across paths: {unique_categories}")
    print(f"Translated category labels: {translated_categories}/{unique_categories} ({translated_categories / unique_categories * 100:.1f}%)" if unique_categories else "Translated category labels: 0")
    print(f"Records with Russian category explanation: {len(records) - missing_ru_explanation}/{len(records)}")
    print(f"Records with curated Russian tool-specific explanation: {specific_ru_description}/{len(records)} ({specific_ru_description / len(records) * 100:.1f}%)" if records else "Records with curated Russian tool-specific explanation: 0")
    print(f"Unique tools with curated Russian explanations: {len(specific_ru_names)}")
    print(f"Records with curated Russian tool-specific explanation: {specific_ru_description}/{len(records)} ({specific_ru_description / len(records) * 100:.1f}%)" if records else "Records with curated Russian tool-specific explanation: 0")
    print(f"Curated descriptions identical to generic category explanation: {weak_specific_description} (should be reviewed)")
    print(f"Records with source description: {source_description_present}/{len(records)}")
    print(f"Source descriptions containing Latin-script terms: {english_description}/{len(records)} (heuristic; not a translation verdict)")
    print(f"Russian purpose repeats category explanation: {same_ru_purpose}/{len(records)}")
    print(f"Duplicate URLs retained across categories: {duplicate_urls}")
    print(f"HTTP (not HTTPS) URLs: {len(non_https)}")
    for url in non_https:
        print(f"  - {url}")
    print(f"Duplicate IDs: {len(ids) - len(set(ids))}")
    missing_urls = sum(not str(record.get("url") or "").strip() for record in records)
    print(f"Records missing a URL: {missing_urls}")
    missing_category_paths = sum(not (record.get("categoryPathRu") or []) for record in records)
    print(f"Records missing a Russian category path: {missing_category_paths}")
    print("Note: a category is counted translated if at least one record provides a non-identical Russian label for it.")
    print("Note: this audit measures coverage and flags follow-up work; it does not test remote URL availability or verify service behavior.")


if __name__ == "__main__":
    main()
