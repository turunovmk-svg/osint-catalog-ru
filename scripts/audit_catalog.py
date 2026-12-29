#!/usr/bin/env python3
"""Report measurable translation and data-quality coverage for the OSINT catalog."""
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "tools.json"

# Brand names, platform names, protocols, and standard technical acronyms are
# intentionally preserved in their conventional form in Russian category paths.
INVARIANT_CATEGORY_LABELS = {
    "Android", "BGP", "Bluesky", "DNSSEC", "Discord", "Ethereum", "Facebook",
    "Flickr", "Instagram", "iOS", "LinkedIn", "Monero", "PHP", "Python",
    "Reddit", "Slack", "Telegram", "Threads", "TikTok", "Unix", "WeChat / LINE",
    "WhatsApp", "Windows", "XOR",
}


def analyze(records):
    """Return deterministic, testable catalog quality metrics."""
    categories = {}
    for record in records:
        source_path = record.get("categoryPath") or [
            record.get("categoryEn") or record.get("category", "")
        ]
        translated_path = record.get("categoryPathRu") or []
        for index, source_label in enumerate(source_path):
            if not source_label:
                continue
            translated_label = (
                translated_path[index] if index < len(translated_path) else ""
            )
            categories.setdefault(source_label, []).append(
                bool(
                    translated_label
                    and translated_label.strip()
                    and (
                        translated_label != source_label
                        or source_label in INVARIANT_CATEGORY_LABELS
                    )
                )
            )

    urls = [str(record.get("url") or "").strip() for record in records]
    specific_names = sorted(
        {
            str(record.get("nameEn") or record.get("nameRu") or "").strip()
            for record in records
            if str(record.get("descriptionRuSpecific") or "").strip()
        }
    )
    specific_records = [
        record for record in records
        if str(record.get("descriptionRuSpecific") or "").strip()
    ]
    def normalized_tool_name(record):
        name = str(record.get("nameEn") or record.get("nameRu") or "").strip()
        # Upstream markers identify how a tool is used in the framework, not
        # a different product; don't flag repeated listings of the same tool.
        name = re.sub(r"\s+\((?:T|R|M|D|R\$)\)$", "", name, flags=re.IGNORECASE)
        return name.casefold()

    description_names = {}
    normalized_descriptions = {}
    for record in specific_records:
        normalized = " ".join(
            str(record.get("descriptionRuSpecific") or "").split()
        ).casefold()
        normalized_descriptions[id(record)] = normalized
        description_names.setdefault(normalized, set()).add(
            normalized_tool_name(record)
        )
    duplicate_specific_description = [
        record for record in specific_records
        if len(description_names[normalized_descriptions[id(record)]]) > 1
    ]
    non_https = sorted(
        {
            url for url in urls
            if url and urlparse(url).scheme == "http"
        }
    )
    return {
        "record_count": len(records),
        "unique_category_count": len(categories),
        "translated_category_count": sum(
            any(occurrences) for occurrences in categories.values()
        ),
        "missing_ru_explanation": [
            record for record in records
            if not str(record.get("descriptionRu") or "").strip()
        ],
        "specific_records": specific_records,
        "duplicate_specific_description": duplicate_specific_description,
        "specific_names": specific_names,
        "weak_specific_description": [
            record for record in specific_records
            if str(record.get("descriptionRuSpecific") or "").strip()
            == str(record.get("descriptionRu") or "").strip()
        ],
        "source_description_present": sum(
            bool(str(record.get("description") or "").strip())
            for record in records
        ),
        "english_description": sum(
            bool(re.search(r"[A-Za-z]{3,}", str(record.get("description") or "")))
            for record in records
        ),
        "same_ru_purpose": sum(
            bool(record.get("descriptionRu"))
            and record.get("descriptionRu") == record.get("purposeRu")
            for record in records
        ),
        "duplicate_url_count": len(urls) - len(set(urls)),
        "non_https_urls": non_https,
        "duplicate_id_count": len(records) - len({
            record.get("id") for record in records
        }),
        "missing_url_count": sum(not url for url in urls),
        "unchecked_status_count": sum(
            not str(record.get("checked") or "").strip()
            for record in records
        ),
        "missing_opsec_note_count": sum(
            not str(record.get("opsecNote") or "").strip()
            for record in records
        ),
        "unknown_opsec_count": sum(
            str(record.get("opsec") or "").casefold() == "unknown"
            for record in records
        ),
        "unknown_pricing_count": sum(
            str(record.get("pricing") or "").casefold() == "unknown"
            for record in records
        ),
        "status_counts": {
            status: sum(record.get("status") == status for record in records)
            for status in ("live", "unconfirmed", "degraded", "down", "defunct")
        },
        "missing_source_url_count": sum(
            not str(record.get("sourceUrl") or "").strip()
            for record in records
        ),
        "missing_purpose_count": sum(
            not str(record.get("purposeRu") or "").strip()
            for record in records
        ),
        "missing_category_path": [
            record for record in records
            if not (record.get("categoryPathRu") or [])
        ],
        "missing_specific_description": [
            record for record in records
            if not str(record.get("descriptionRuSpecific") or "").strip()
        ],
    }


def main():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    records = data["tools"]
    metrics = analyze(records)
    count = metrics["record_count"]
    category_count = metrics["unique_category_count"]
    translated_count = metrics["translated_category_count"]
    specific_count = len(metrics["specific_records"])
    print("OSINT CATALOG QUALITY AUDIT")
    print(f"Records: {count}")
    print(f"Unique category labels across paths: {category_count}")
    print(
        f"Translated category labels: {translated_count}/{category_count} "
        f"({translated_count / category_count * 100:.1f}%)"
        if category_count else "Translated category labels: 0"
    )
    print(
        f"Records with Russian category explanation: "
        f"{count - len(metrics['missing_ru_explanation'])}/{count}"
    )
    print(
        f"Records with curated Russian tool-specific explanation: "
        f"{specific_count}/{count} ({specific_count / count * 100:.1f}%)"
        if count else "Records with curated Russian tool-specific explanation: 0"
    )
    print(f"Unique tool names with curated Russian explanations: {len(metrics['specific_names'])}")
    print(f"Records sharing a duplicate curated Russian explanation: {len(metrics['duplicate_specific_description'])} (should be reviewed)")
    print(
        "Curated descriptions identical to generic category explanation: "
        f"{len(metrics['weak_specific_description'])} (should be reviewed)"
    )
    print(f"Records with source description: {metrics['source_description_present']}/{count}")
    print(
        f"Source descriptions containing Latin-script terms: "
        f"{metrics['english_description']}/{count} "
        "(heuristic; not a translation verdict)"
    )
    print(f"Russian purpose repeats category explanation: {metrics['same_ru_purpose']}")
    print(f"Duplicate URLs retained across categories: {metrics['duplicate_url_count']}")
    print(f"HTTP (not HTTPS) URLs: {len(metrics['non_https_urls'])}")
    for url in metrics["non_https_urls"]:
        print(f"  - {url}")
    print(f"Duplicate IDs: {metrics['duplicate_id_count']}")
    print(f"Records missing a URL: {metrics['missing_url_count']}")
    print(f"Records without a recorded verification date: {metrics['unchecked_status_count']} (status freshness unverified)")
    print(f"Records without an OPSEC note: {metrics['missing_opsec_note_count']}")
    print(f"Records with unknown OPSEC classification: {metrics['unknown_opsec_count']}")
    print(f"Records with unknown pricing: {metrics['unknown_pricing_count']}")
    print(f"Records without a source URL: {metrics['missing_source_url_count']}")
    print(f"Records without a Russian purpose statement: {metrics['missing_purpose_count']}")
    print("Status counts (recorded status, not live verification):")
    for status, status_count in metrics["status_counts"].items():
        print(f"  - {status}: {status_count}")
    print(f"Records missing a Russian category path: {len(metrics['missing_category_path'])}")
    gaps = metrics["missing_specific_description"]
    print(f"Records still needing a curated Russian explanation: {len(gaps)}/{count}")
    for record in gaps[:15]:
        name = str(record.get("nameRu") or record.get("nameEn") or record.get("id") or "?")
        print(f"  - {name} [{record.get('id', 'no-id')}]")
    if len(gaps) > 15:
        print(f"  ... and {len(gaps) - 15} more; see data/tools.json")
    print("Note: category coverage counts a source label as translated when any occurrence has a non-identical Russian label.")
    print("Note: Latin-script detection is heuristic; it does not determine whether a source description needs translation.")
    print("Note: this audit measures coverage and flags follow-up work; it does not test remote URL availability or verify service behavior.")


if __name__ == "__main__":
    main()
