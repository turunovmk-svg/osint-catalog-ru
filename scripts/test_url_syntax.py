#!/usr/bin/env python3
"""Unit tests for URL syntax validation; no network requests."""
import importlib.util
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("check_url_syntax", Path(__file__).with_name("check_url_syntax.py"))
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class UrlSyntaxTests(unittest.TestCase):
    def test_accepts_valid_http_and_https_urls(self):
        for value in ("https://example.org/", "http://example.org:8080/path?q=a%20b", "https://xn--e1afmkfd.xn--p1ai/"):
            with self.subTest(value=value):
                self.assertEqual(MODULE.validate_url(value), [])

    def test_rejects_bad_scheme_and_missing_host(self):
        self.assertTrue(MODULE.validate_url("javascript:alert(1)"))
        self.assertTrue(MODULE.validate_url("https:///path"))

    def test_rejects_whitespace_and_unescaped_reserved_characters(self):
        for value in ("https://example.org/a b", "https://example.org/?q=<user>", "https://example.org/a|b"):
            with self.subTest(value=value):
                self.assertTrue(MODULE.validate_url(value))

    def test_rejects_bad_percent_escapes(self):
        self.assertTrue(MODULE.validate_url("https://example.org/%ZZ"))

    def test_rejects_invalid_ports_and_credentials(self):
        self.assertTrue(MODULE.validate_url("https://example.org:99999/"))
        self.assertTrue(MODULE.validate_url("https://user:pass@example.org/"))

if __name__ == "__main__":
    unittest.main()
