#!/usr/bin/env python3
"""Unit tests for deterministic catalog quality audit metrics."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "audit_catalog", ROOT / "scripts" / "audit_catalog.py"
)
audit_catalog = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_catalog)


def test_metrics_distinguish_coverage_from_quality():
    records = [
        {
            "id": "translated",
            "nameEn": "Alpha",
            "nameRu": "Альфа",
            "categoryEn": "People",
            "categoryPath": ["People", "Username"],
            "categoryPathRu": ["Люди", "Поиск по никам"],
            "description": "A source description with OSINT terms",
            "descriptionRu": "Общее описание",
            "purposeRu": "Другая цель",
            "descriptionRuSpecific": "Подробное русское объяснение конкретного инструмента.",
            "url": "https://example.org/a",
            "sourceUrl": "https://example.org/source.json",
            "opsecNote": "Не передавайте секретные данные.",
            "opsec": "passive",
            "pricing": "free",
        },
        {
            "id": "generic",
            "nameEn": "Beta",
            "nameRu": "Бета",
            "categoryEn": "People",
            "categoryPath": ["People", "DNSSEC"],
            "categoryPathRu": ["Люди", "DNSSEC"],
            "description": "",
            "descriptionRu": "Подробное русское объяснение конкретного инструмента.",
            "purposeRu": "Подробное русское объяснение конкретного инструмента.",
            "descriptionRuSpecific": "Подробное русское объяснение конкретного инструмента.",
            "url": "http://example.org/b",
            "sourceUrl": "",
            "opsecNote": "",
            "opsec": "unknown",
            "pricing": "unknown",
        },
        {
            "id": "missing",
            "nameEn": "Gamma",
            "nameRu": "Гамма",
            "categoryEn": "Unknown",
            "categoryPath": ["Unknown"],
            "categoryPathRu": [],
            "description": "Русский текст",
            "descriptionRu": "",
            "purposeRu": "",
            "descriptionRuSpecific": "",
            "url": "https://example.org/a",
            "sourceUrl": "",
            "opsecNote": "",
            "opsec": "active",
            "pricing": "paid",
        },
    ]

    result = audit_catalog.analyze(records)

    assert result["record_count"] == 3
    assert result["unique_category_count"] == 4
    assert result["translated_category_count"] == 3
    assert len(result["missing_ru_explanation"]) == 1
    assert len(result["specific_records"]) == 2
    assert result["specific_names"] == ["Alpha", "Beta"]
    assert len(result["weak_specific_description"]) == 1
    assert len(result["duplicate_specific_description"]) == 2
    assert result["source_description_present"] == 2
    assert result["english_description"] == 1
    assert result["same_ru_purpose"] == 1
    assert result["duplicate_url_count"] == 1
    assert result["non_https_urls"] == ["http://example.org/b"]
    assert result["duplicate_id_count"] == 0
    assert result["missing_url_count"] == 0
    assert result["unchecked_status_count"] == 3
    assert result["missing_opsec_note_count"] == 2
    assert result["unknown_opsec_count"] == 1
    assert result["unknown_pricing_count"] == 1
    assert result["missing_source_url_count"] == 2
    assert result["missing_purpose_count"] == 1
    assert result["status_counts"] == {
        "live": 0, "unconfirmed": 0, "degraded": 0, "down": 0, "defunct": 0
    }
    assert len(result["missing_category_path"]) == 1
    assert len(result["missing_specific_description"]) == 1


def test_duplicate_descriptions_ignore_same_tool_markers():
    shared = "Подробное русское описание конкретного инструмента для проверки."
    same_tool = [
        {"nameEn": "Sherlock (T)", "descriptionRuSpecific": shared},
        {"nameEn": "Sherlock", "descriptionRuSpecific": shared},
        {"nameEn": "Sherlock (R)", "descriptionRuSpecific": shared},
    ]
    result = audit_catalog.analyze(same_tool)
    assert result["duplicate_specific_description"] == []

    different_tool = same_tool + [
        {"nameEn": "Unrelated Tool", "descriptionRuSpecific": shared},
    ]
    result = audit_catalog.analyze(different_tool)
    assert len(result["duplicate_specific_description"]) == 4


def test_empty_catalog_metrics_are_safe():
    result = audit_catalog.analyze([])

    assert result["record_count"] == 0
    assert result["unique_category_count"] == 0
    assert result["translated_category_count"] == 0
    assert result["duplicate_url_count"] == 0
    assert result["duplicate_specific_description"] == []
    assert result["duplicate_id_count"] == 0
    assert result["missing_url_count"] == 0
    assert result["unchecked_status_count"] == 0


if __name__ == "__main__":
    test_metrics_distinguish_coverage_from_quality()
    test_empty_catalog_metrics_are_safe()
    test_duplicate_descriptions_ignore_same_tool_markers()
    print("Catalog audit tests passed: coverage metrics, duplicate descriptions, quality flags, and empty input.")
