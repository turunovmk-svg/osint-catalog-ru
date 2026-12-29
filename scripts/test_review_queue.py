#!/usr/bin/env python3
"""Tests for CSV review queue issue selection and deterministic ordering."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "export_review_queue", ROOT / "scripts" / "export_review_queue.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_issue_rows_cover_quality_gaps():
    records = [
        {
            "id": "a", "nameRu": "Альфа", "nameEn": "Alpha",
            "url": "https://example.org/a", "categoryRu": "Поиск",
            "status": "unconfirmed", "checked": "", "opsec": "unknown",
            "pricing": "unknown", "sourceUrl": "", "opsecNote": "",
            "purposeRu": "", "descriptionRuSpecific": "Одинаковое русское описание.",
        },
        {
            "id": "b", "nameRu": "Бета", "nameEn": "Beta",
            "url": "https://example.org/b", "categoryRu": "Поиск",
            "status": "unconfirmed", "checked": "2026-12-29", "opsec": "passive",
            "pricing": "free", "sourceUrl": "https://example.org/source.json",
            "opsecNote": "Не отправляйте чувствительные данные.",
            "purposeRu": "Назначение", "descriptionRuSpecific": "Одинаковое русское описание.",
        },
    ]
    rows = MODULE.build_review_rows(records)
    issues_by_id = {
        ident: {row["issue"] for row in rows if row["id"] == ident}
        for ident in ("a", "b")
    }
    assert issues_by_id["a"] == {
        "missing_checked_date", "missing_opsec_note", "unknown_opsec",
        "unknown_pricing", "missing_source_url", "missing_russian_purpose",
        "duplicate_specific_description",
    }
    assert issues_by_id["b"] == {"duplicate_specific_description"}
    assert rows == sorted(rows, key=lambda row: (row["issue"], row["id"], row["url"]))


def test_empty_records_produce_no_issue_rows():
    assert MODULE.build_review_rows([]) == []


if __name__ == "__main__":
    test_issue_rows_cover_quality_gaps()
    test_empty_records_produce_no_issue_rows()
    print("Review queue tests passed.")
