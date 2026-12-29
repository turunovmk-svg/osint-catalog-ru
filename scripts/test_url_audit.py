#!/usr/bin/env python3
"""Unit tests for the opt-in URL audit without making network requests."""
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).with_name("check_urls.py")
SPEC = importlib.util.spec_from_file_location("check_urls", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class UrlAuditTests(unittest.TestCase):
    def test_accepts_successful_https_head(self):
        with patch.object(MODULE, "request_status", return_value=(200, "https://example.org/", "")) as request:
            result = MODULE.check_url("https://example.org", 1.0)
        self.assertTrue(result["ok"])
        self.assertEqual(result["status"], 200)
        self.assertEqual(result["method"], "HEAD")
        request.assert_called_once_with("https://example.org", "HEAD", 1.0)

    def test_falls_back_to_get_when_head_is_blocked(self):
        with patch.object(MODULE, "request_status", side_effect=[
            (405, "https://example.org", "Method Not Allowed"),
            (206, "https://example.org", ""),
        ]) as request:
            result = MODULE.check_url("https://example.org", 1.0)
        self.assertTrue(result["ok"])
        self.assertEqual(result["status"], 206)
        self.assertEqual(result["method"], "GET")
        self.assertEqual(request.call_count, 2)

    def test_marks_server_errors_as_not_ok(self):
        with patch.object(MODULE, "request_status", return_value=(503, "https://example.org", "Unavailable")):
            result = MODULE.check_url("https://example.org", 1.0)
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], 503)

    def test_rejects_non_http_url_without_network_request(self):
        with patch.object(MODULE, "request_status") as request:
            result = MODULE.check_url("javascript:alert(1)", 1.0)
        self.assertFalse(result["ok"])
        self.assertIsNone(result["status"])
        request.assert_not_called()

    def test_rejects_local_and_private_targets_without_network_request(self):
        targets = [
            "http://localhost/admin",
            "http://service.local/status",
            "http://127.0.0.1/",
            "http://192.168.1.1/",
            "http://[::1]/",
        ]
        for target in targets:
            with self.subTest(target=target), patch.object(MODULE, "request_status") as request:
                result = MODULE.check_url(target, 1.0)
                self.assertFalse(result["ok"])
                self.assertIsNone(result["status"])
                request.assert_not_called()

    def test_redirect_handler_blocks_private_redirects(self):
        handler = MODULE.SafeRedirectHandler()
        request = MODULE.Request("https://public.example/")
        with self.assertRaises(MODULE.URLError):
            handler.redirect_request(request, None, 302, "Found", {}, "http://127.0.0.1/admin")

    def test_redirect_handler_allows_public_redirects(self):
        handler = MODULE.SafeRedirectHandler()
        request = MODULE.Request("https://public.example/")
        redirected = handler.redirect_request(request, None, 302, "Found", {}, "https://example.org/next")
        self.assertEqual(redirected.full_url, "https://example.org/next")

    def test_rejects_embedded_credentials_without_network_request(self):
        with patch.object(MODULE, "request_status") as request:
            result = MODULE.check_url("https://user:secret@example.org/", 1.0)
        self.assertFalse(result["ok"])
        self.assertIn("credentials", result["error"])
        request.assert_not_called()


if __name__ == "__main__":
    unittest.main()
