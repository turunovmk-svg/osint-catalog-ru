#!/usr/bin/env python3
"""Real Chromium smoke tests for search, filters, favorites, details, and offline fallback."""
import json
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_COUNT = len(json.loads((ROOT / "data" / "tools.json").read_text(encoding="utf-8"))["tools"])
HOST = "localhost"
PORT = int(os.environ.get("OSINT_TEST_PORT", "8765"))
BASE_URL = f"http://{HOST}:{PORT}/"


class CatalogBrowserSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = subprocess.Popen(
            [sys.executable, "-m", "http.server", str(PORT), "--bind", HOST],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        for _ in range(60):
            if cls.server.poll() is not None:
                raise RuntimeError("local HTTP server exited before startup")
            try:
                with urlopen(BASE_URL, timeout=1):
                    break
            except (URLError, TimeoutError):
                time.sleep(0.25)
        else:
            cls.server.terminate()
            raise RuntimeError("local HTTP server did not start")
        cls.playwright = sync_playwright().start()
        launch_options = {"headless": True}
        # GitHub-hosted Ubuntu images include stable Chrome. Using it in CI
        # avoids a second, network-heavy browser download while local runs keep
        # using Playwright's pinned Chromium by default.
        channel = os.environ.get("PLAYWRIGHT_CHANNEL", "").strip()
        if channel:
            launch_options["channel"] = channel
        cls.browser = cls.playwright.chromium.launch(**launch_options)

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "browser"):
            cls.browser.close()
        if hasattr(cls, "playwright"):
            cls.playwright.stop()
        if hasattr(cls, "server"):
            cls.server.terminate()
            try:
                cls.server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                cls.server.kill()

    def setUp(self):
        self.context = self.browser.new_context(
            viewport={"width": 1365, "height": 900},
            service_workers="allow",
        )
        self.page = self.context.new_page()
        errors = []
        self.page.on("pageerror", lambda error: errors.append(str(error)))
        self.page.goto(BASE_URL, wait_until="networkidle")
        self.page.locator("#status").wait_for()
        self.page.wait_for_function(
            f"() => document.querySelector('#resultsSummary').textContent.replace(/\\s/g, '').includes('{EXPECTED_COUNT}')",
            timeout=15000,
        )
        self.assertIn(str(EXPECTED_COUNT), self.page.locator("#resultsSummary").inner_text().replace(" ", ""))
        self.page_errors = errors

    def tearDown(self):
        self.context.close()

    def test_search_filters_details_and_favorites(self):
        cards = self.page.locator(".tool-card")
        self.assertEqual(cards.count(), EXPECTED_COUNT)

        search = self.page.locator("#search")
        search.fill("Sherlock")
        self.assertGreater(cards.count(), 0)
        self.assertLess(cards.count(), EXPECTED_COUNT)
        self.assertTrue(cards.first.locator("h2").inner_text().lower().find("sherlock") >= 0)

        # Russian tool-specific descriptions must participate in search too.
        search.fill("приблизительным совпадением")
        self.assertGreater(cards.count(), 0)
        self.assertTrue(all(
            "приблизительным совпадением" in card.inner_text().lower()
            for card in cards.all()
        ))

        search.fill("no-such-osint-tool-xyz")
        self.assertEqual(cards.count(), 0)
        self.page.locator("[data-clear-empty]").click()
        self.assertEqual(cards.count(), EXPECTED_COUNT)
        self.assertEqual(search.input_value(), "", "empty-state reset should clear the search query")

        # The slash shortcut should focus search without scrolling or filtering.
        search.blur()
        self.page.keyboard.press("/")
        self.assertTrue(search.evaluate("(element) => document.activeElement === element"))
        self.assertEqual(cards.count(), EXPECTED_COUNT)

        # Modified shortcuts and editable content must not hijack the search field.
        search.blur()
        self.page.keyboard.press("Alt+/")
        self.assertFalse(search.evaluate("(element) => document.activeElement === element"),
                         "Alt+/ should not trigger the global search shortcut")
        editable = self.page.evaluate("""() => {
          const element = document.createElement("div");
          element.contentEditable = "true";
          element.id = "shortcut-editable-test";
          document.body.appendChild(element);
          element.focus();
          return element.id;
        }""")
        self.page.keyboard.press("/")
        self.assertEqual(self.page.evaluate("document.activeElement.id"), editable,
                         "slash inside contenteditable must remain local input")
        self.assertEqual(self.page.locator("#shortcut-editable-test").inner_text(), "/")
        self.page.locator("#shortcut-editable-test").evaluate("(element) => element.remove()")

        # A slash typed inside the search field is literal input, not a shortcut.
        search.fill("Sherlock")
        self.page.keyboard.press("/")
        self.assertEqual(search.input_value(), "Sherlock/")
        self.page.get_by_role("button", name="Сбросить фильтры").click()
        self.assertEqual(cards.count(), EXPECTED_COUNT)
        search.blur()

        category = self.page.locator("#categoryFilter")
        first_category = category.locator("option").nth(1).get_attribute("value")
        self.assertTrue(first_category)
        category.select_option(first_category)
        filtered_count = cards.count()
        self.assertGreater(filtered_count, 0)
        self.assertLess(filtered_count, EXPECTED_COUNT)
        self.page.get_by_role("button", name="Сбросить фильтры").click()
        self.assertEqual(cards.count(), EXPECTED_COUNT)

        opsec = self.page.locator("#opsecFilter")
        opsec.select_option("passive")
        passive_count = cards.count()
        self.assertGreater(passive_count, 0)
        self.assertLess(passive_count, EXPECTED_COUNT)
        self.assertTrue(all("Пассивный сбор" in card.inner_text() for card in cards.all()))
        opsec.select_option("unknown")
        unknown_count = cards.count()
        self.assertGreater(unknown_count, 0)
        self.assertLess(unknown_count, EXPECTED_COUNT)
        self.assertTrue(all("Режим сбора не указан" in card.inner_text() for card in cards.all()))
        opsec.select_option("")

        pricing = self.page.locator("#pricingFilter")
        pricing.select_option("unknown")
        unknown_pricing_count = cards.count()
        self.assertEqual(unknown_pricing_count, 80)
        self.assertTrue(all("Стоимость неизвестна" in card.inner_text() for card in cards.all()))
        pricing.select_option("free")
        self.assertGreater(cards.count(), 0)
        self.assertTrue(all("Бесплатно" in card.inner_text() for card in cards.all()))
        self.page.get_by_role("button", name="Сбросить фильтры").click()
        self.assertEqual(cards.count(), EXPECTED_COUNT)

        status_filter = self.page.locator("#statusFilter")
        status_filter.select_option("unconfirmed")
        self.assertEqual(cards.count(), 78)
        self.page.get_by_role("button", name="Сбросить фильтры").click()
        self.assertEqual(cards.count(), EXPECTED_COUNT)

        marker = self.page.locator("#markerFilter")
        marker.select_option("T")
        marker_count = cards.count()
        self.assertGreater(marker_count, 0)
        self.assertTrue(all("T" in card.locator(".chip").all_inner_texts() for card in cards.all()))
        self.page.get_by_role("button", name="Сбросить фильтры").click()
        self.assertEqual(cards.count(), EXPECTED_COUNT)

        cards.first.locator("[data-favorite]").click()
        self.assertEqual(cards.first.locator("[data-favorite]").get_attribute("aria-pressed"), "true")
        self.page.reload(wait_until="networkidle")
        self.page.wait_for_function(
            f"() => document.querySelector('#resultsSummary').textContent.replace(/\\s/g, '').includes('{EXPECTED_COUNT}')",
            timeout=15000,
        )
        cards = self.page.locator(".tool-card")
        self.assertEqual(cards.first.locator("[data-favorite]").get_attribute("aria-pressed"), "true",
                         "favorite should persist across a page reload")
        self.page.locator("#favBtn").click()
        self.assertEqual(cards.count(), 1)
        cards.first.locator("[data-favorite]").click()
        self.assertEqual(cards.count(), 0)
        self.page.locator("#favBtn").click()
        self.assertEqual(cards.count(), EXPECTED_COUNT)

        cards.first.get_by_role("button", name="Подробнее").click()
        dialog = self.page.locator("#toolDialog")
        self.assertTrue(dialog.evaluate("(element) => element.open"))
        self.assertTrue(dialog.locator("#dialogTitle").inner_text().strip())
        self.assertIn("не проверен автоматически", dialog.locator("#dialogContent").inner_text())
        self.assertIn("Источник записи", dialog.locator("#dialogContent").inner_text())
        self.assertTrue(dialog.locator('#dialogContent a[href^="https://"]').count() >= 1,
                        "details should expose safe HTTP(S) source and tool links")
        self.page.keyboard.press("Escape")
        self.assertFalse(dialog.evaluate("(element) => element.open"), "Escape should dismiss the native details dialog")
        cards.first.get_by_role("button", name="Подробнее").click()
        self.assertTrue(dialog.evaluate("(element) => element.open"))
        dialog.locator(".dialog-close").click()
        self.assertFalse(dialog.evaluate("(element) => element.open"))
        self.assertEqual(self.page_errors, [], "browser console raised uncaught page errors")

    def test_catalog_load_error_has_retry_and_recovers(self):
        attempts = {"count": 0}

        def fail_once_then_continue(route):
            attempts["count"] += 1
            if attempts["count"] == 1:
                route.fulfill(status=503, body="temporarily unavailable")
            else:
                route.continue_()

        # Use a clean context without a service worker so its cache-first
        # strategy cannot bypass the intentionally failed first network request.
        self.context.close()
        self.context = self.browser.new_context(
            viewport={"width": 1365, "height": 900},
            service_workers="block",
        )
        self.page = self.context.new_page()
        errors = []
        self.page.on("pageerror", lambda error: errors.append(str(error)))
        self.page_errors = errors
        self.page.route("**/data/tools.json", fail_once_then_continue)
        self.page.goto(BASE_URL, wait_until="networkidle")
        retry = self.page.locator("[data-retry-load]")
        retry.wait_for(state="visible", timeout=5000)
        self.assertIn("ОШИБКА ЗАГРУЗКИ", self.page.locator("#resultsSummary").inner_text())
        retry.click()
        self.page.wait_for_function(
            f"() => document.querySelector('#resultsSummary').textContent.replace(/\\s/g, '').includes('{EXPECTED_COUNT}')",
            timeout=15000,
        )
        self.assertEqual(self.page.locator(".tool-card").count(), EXPECTED_COUNT)
        self.assertGreaterEqual(attempts["count"], 2)
        self.assertEqual(self.page_errors, [], "retry flow raised an uncaught browser error")

    def test_malformed_favorites_storage_does_not_break_catalog(self):
        self.page.evaluate('localStorage.setItem("osint-catalog-ru:favorites:v1", "{not-json")')
        self.page.reload(wait_until="networkidle")
        self.page.wait_for_function(
            f"() => document.querySelector('#resultsSummary').textContent.replace(/\\s/g, '').includes('{EXPECTED_COUNT}')",
            timeout=15000,
        )
        self.assertEqual(self.page.locator(".tool-card").count(), EXPECTED_COUNT)
        self.assertEqual(self.page_errors, [], "malformed favorites storage caused a browser error")
        self.page.locator(".tool-card").first.locator("[data-favorite]").click()
        self.assertEqual(self.page.locator(".tool-card").first.locator("[data-favorite]").get_attribute("aria-pressed"), "true")

    def test_mobile_layout_and_offline_reload(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.assertEqual(self.page.locator(".tool-card").count(), EXPECTED_COUNT)
        dimensions = self.page.evaluate("""() => ({
          viewport: document.documentElement.clientWidth,
          document: document.documentElement.scrollWidth,
          cards: getComputedStyle(document.querySelector('.tools-grid')).gridTemplateColumns
        })""")
        self.assertLessEqual(dimensions["document"], dimensions["viewport"] + 1,
                             f"horizontal overflow on mobile: {dimensions}")
        self.assertEqual(len(dimensions["cards"].split()), 1,
                         f"mobile cards should use a single column: {dimensions}")

        self.page.evaluate("""Promise.race([
            navigator.serviceWorker.ready.then(() => true),
            new Promise((_, reject) => setTimeout(
                () => reject(new Error("Service worker activation timed out")), 10000
            ))
        ])""")
        self.page.wait_for_timeout(1200)
        self.context.set_offline(True)
        self.page.reload(wait_until="domcontentloaded", timeout=15000)
        self.page.locator("#status").wait_for()
        self.page.wait_for_function(
            f"() => document.querySelector('#resultsSummary').textContent.replace(/\\s/g, '').includes('{EXPECTED_COUNT}')",
            timeout=10000,
        )
        self.assertEqual(self.page.locator(".tool-card").count(), EXPECTED_COUNT)


if __name__ == "__main__":
    unittest.main(verbosity=2)
