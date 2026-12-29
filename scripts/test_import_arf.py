#!/usr/bin/env python3
"""Tests for reproducible local-snapshot imports; tests never access the network."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from import_arf import flatten, stable_id, validate_snapshot  # noqa: E402


class ImportSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.source = {
            "name": "OSINT Framework",
            "type": "folder",
            "children": [
                {
                    "name": "Search",
                    "type": "folder",
                    "children": [
                        {
                            "name": "Example Search",
                            "type": "url",
                            "url": "https://example.org/search",
                            "description": "Search public sources",
                            "registration": False,
                            "localInstall": False,
                            "googleDork": False,
                            "editUrl": False,
                            "pricing": "free",
                            "opsec": "passive",
                        }
                    ],
                }
            ],
        }

    def test_stable_id_is_deterministic(self):
        args = ("https://example.org/", ["Search"], "Example", 1)
        self.assertEqual(stable_id(*args), stable_id(*args))

    def test_flatten_preserves_category_and_url(self):
        records = []
        flatten(self.source, [], records, "https://example.org/arf.json")
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["categoryPath"], ["Search"])
        self.assertEqual(records[0]["categoryPathRu"], ["Поиск"])
        self.assertEqual(records[0]["url"], "https://example.org/search")
        self.assertEqual(records[0]["checked"], "")
        self.assertEqual(records[0]["sourceUrl"], "https://example.org/arf.json")

    def test_cli_reads_local_snapshot_without_network(self):
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            source_path = temp_path / "snapshot.json"
            output_path = temp_path / "generated.json"
            # Importer's safety threshold is 500 records; use repeated valid
            # source nodes with distinct names/URLs to exercise the full CLI.
            source = {"type": "folder", "name": "OSINT Framework", "children": []}
            for index in range(501):
                source["children"].append({
                    "type": "url", "name": f"Tool {index}",
                    "url": f"https://example.org/tool/{index}",
                    "description": "Fixture only",
                })
            source_path.write_text(json.dumps(source), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "import_arf.py"),
                 "--input", str(source_path), "--output", str(output_path)],
                cwd=ROOT, capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("no network requests were made", result.stdout)
            generated = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(generated["metadata"]["count"], 501)
            self.assertEqual(len(generated["tools"]), 501)
            self.assertTrue(all(not row["checked"] for row in generated["tools"]))
            import hashlib
            self.assertEqual(
                generated["metadata"]["sourceSnapshotSha256"],
                hashlib.sha256(source_path.read_bytes()).hexdigest(),
            )
            self.assertIn("Source snapshot SHA-256:", result.stdout)

    def test_malformed_snapshot_structure_is_rejected(self):
        invalid_sources = [
            [],
            {"type": "url", "name": "not a root folder", "url": "https://example.org"},
            {"type": "folder", "name": "root", "children": {}},
            {"type": "folder", "name": "root", "children": [{"type": "folder", "name": "broken"}]},
            {"type": "folder", "name": "root", "children": [{"type": "url", "name": "missing URL"}]},
        ]
        for source in invalid_sources:
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    validate_snapshot(source)

    def test_bad_local_json_fails_cleanly(self):
        with tempfile.TemporaryDirectory() as temp:
            source_path = Path(temp) / "bad.json"
            source_path.write_text("{broken", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "import_arf.py"),
                 "--input", str(source_path), "--output", str(Path(temp) / "out.json")],
                cwd=ROOT, capture_output=True, text=True, timeout=10,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Cannot read input snapshot", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
