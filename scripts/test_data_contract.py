#!/usr/bin/env python3
"""Unit tests for the offline catalog data contract."""
import copy
import json
import unittest
from pathlib import Path

from check_data_contract import validate_catalog, validate_record

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "data" / "tools.json").read_text(encoding="utf-8"))


class CatalogDataContractTests(unittest.TestCase):
    def test_repository_catalog_passes(self):
        self.assertEqual(validate_catalog(CATALOG), [])

    def test_valid_record_passes(self):
        self.assertEqual(validate_record(CATALOG["tools"][0]), [])

    def test_invalid_marker_is_rejected(self):
        record = copy.deepcopy(CATALOG["tools"][0])
        record["markers"] = ["X"]
        self.assertTrue(any("markers may contain only" in e for e in validate_record(record)))

    def test_duplicate_markers_are_rejected(self):
        record = copy.deepcopy(CATALOG["tools"][0])
        record["markers"] = ["T", "T"]
        self.assertTrue(any("markers must not contain duplicates" in e for e in validate_record(record)))

    def test_invalid_status_is_rejected(self):
        record = copy.deepcopy(CATALOG["tools"][0])
        record["status"] = "verified-safe"
        self.assertTrue(any("status must be" in e for e in validate_record(record)))

    def test_opsec_is_case_insensitive_for_legacy_values(self):
        record = copy.deepcopy(CATALOG["tools"][0])
        record["opsec"] = "Unknown"
        self.assertEqual(validate_record(record), [])

    def test_non_boolean_flag_is_rejected(self):
        record = copy.deepcopy(CATALOG["tools"][0])
        record["registration"] = "false"
        self.assertTrue(any("registration must be a boolean" in e for e in validate_record(record)))

    def test_mismatched_category_paths_are_rejected(self):
        record = copy.deepcopy(CATALOG["tools"][0])
        record["categoryPathRu"] = record["categoryPathRu"][:-1]
        self.assertTrue(any("must have equal lengths" in e for e in validate_record(record)))

    def test_invalid_checked_date_is_rejected(self):
        record = copy.deepcopy(CATALOG["tools"][0])
        record["checked"] = "29/12/2026"
        self.assertTrue(any("checked must use YYYY-MM-DD" in e for e in validate_record(record)))

    def test_empty_checked_date_is_allowed(self):
        record = copy.deepcopy(CATALOG["tools"][0])
        record["checked"] = ""
        self.assertEqual(validate_record(record), [])

    def test_metadata_count_mismatch_is_rejected(self):
        data = copy.deepcopy(CATALOG)
        data["metadata"]["count"] += 1
        self.assertTrue(any("metadata.count" in e for e in validate_catalog(data)))

    def test_duplicate_url_metadata_mismatch_is_rejected(self):
        data = copy.deepcopy(CATALOG)
        data["metadata"]["duplicateUrls"] += 1
        self.assertTrue(any("metadata.duplicateUrls" in e for e in validate_catalog(data)))

    def test_non_object_record_is_rejected(self):
        data = copy.deepcopy(CATALOG)
        data["tools"][0] = None
        self.assertTrue(any("tools[1] must be an object" in e for e in validate_catalog(data)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
