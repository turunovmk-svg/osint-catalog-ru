#!/usr/bin/env python3
"""Static contract checks for the Russian catalog UI and offline shell."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
html = (ROOT / "index.html").read_text(encoding="utf-8")
app = (ROOT / "app.js").read_text(encoding="utf-8")
worker = (ROOT / "service-worker.js").read_text(encoding="utf-8")
css = (ROOT / "styles.css").read_text(encoding="utf-8")


def require(condition, message):
    if not condition:
        sys.exit("ERROR: " + message)


html_ids = set(re.findall(r'\bid=["\']([^"\']+)["\']', html))
app_ids = set(re.findall(r'\$\("#([A-Za-z][\w-]*)"\)', app))
missing = sorted(app_ids - html_ids)
require(not missing, "app.js selectors absent from index.html: " + ", ".join(missing))

match = re.search(r"const APP_SHELL = \[(.*?)\];", worker, re.S)
require(match is not None, "service worker APP_SHELL missing")
assets = re.findall(r'["\']([^"\']+)["\']', match.group(1))
for asset in assets:
    require(not asset.startswith(("http://", "https://", "/")) and ".." not in Path(asset).parts,
            "unsafe APP_SHELL path: " + asset)
    relative = asset.removeprefix("./")
    target = ROOT / ("index.html" if relative in ("", ".") else relative)
    require(target.is_file(), "APP_SHELL asset missing: " + asset)

require(re.search(r'const CACHE_NAME = ["\']osint-catalog-ru-v\d+["\']', worker) is not None,
        "explicit versioned cache name missing")
require('fetch("data/tools.json")' in app and "FAVORITES_KEY" in app,
        "catalog loading or favorites persistence contract missing")

# Guard dynamic data before it is inserted into HTML and links opened in new tabs.
require("const escapeHtml =" in app and '"&": "&amp;"' in app and '"<": "&lt;"' in app,
        "HTML escaping helper missing")
require('const isSafeUrl = (value) =>' in app and
        'u.protocol === "https:" || u.protocol === "http:"' in app,
        "external links must be restricted to HTTP(S)")
require('target="_blank" rel="noopener noreferrer"' in app,
        "external links must isolate the opener")
require("escapeHtml(title)" in app and "escapeHtml(description)" in app and
        "escapeHtml(tool.url)" in app,
        "tool names, descriptions, and URLs must be HTML-escaped")
require('response.ok' in app and 'catch((error) =>' in app,
        "catalog loading must handle HTTP and network failures")
require('data-clear-empty' in app and 'els.clear?.click()' in app,
        "empty search results must offer a working reset control")
require('data-retry-load' in app and 'const loadCatalog = () =>' in app and
        'loadCatalog();' in app,
        "catalog load errors must offer an in-app retry action")

# Essential Russian-language and keyboard/accessibility affordances.
require(re.search(r'<html\b[^>]*\blang=["\']ru["\']', html) is not None,
        "document language must be Russian")
require('name="viewport"' in html, "mobile viewport metadata missing")
require('id="status"' in html and 'aria-live="polite"' in html,
        "status updates must be announced to assistive technology")
require('id="toolDialog"' in html and 'aria-labelledby="dialogTitle"' in html,
        "details dialog must have an accessible label")
require('Записанная метка статуса:' in app and 'не проверен автоматически' in app,
        "tool details must distinguish recorded catalog status from verified availability")
require('Стоимость неизвестна' in app and 'Условно бесплатно' in app,
        "pricing enum values must have user-facing Russian labels")
require('pricingLabel(tool.pricing)' in app and 'Стоимость: неизвестна' in app,
        "details must show human-readable Russian pricing rather than raw enum values")
require('tool.sourceUrl' in app and 'Источник записи' in app,
        "tool details must expose the recorded source URL when safe")
require('Режим сбора не указан' in app and 'opsecValue(tool) === "active"' in app,
        "cards must make unknown OPSEC metadata explicit rather than silently omitting it")
require('id="pricingFilter"' in html and 'id="statusFilter"' in html,
        "pricing and recorded-status filters must be available in the UI")
require('els.pricing.value' in app and 'els.statusFilter.value' in app,
        "pricing and recorded-status filters must affect the visible catalog")
require('pricingLabel(tool.pricing) || "Стоимость неизвестна"' in app,
        "unknown or missing pricing metadata must remain visible on every card")
require('const CACHE_NAME = "osint-catalog-ru-v4"' in worker,
        "service-worker cache version must be bumped when deployed app assets change")
require('event.key === "/"' in app and 'els.search.focus()' in app,
        "slash shortcut to focus search missing")
require("active.isContentEditable" in app and "!event.altKey" in app and
        "!event.defaultPrevented" in app,
        "slash shortcut must respect editable content and modified/prevented key events")
require('try { localStorage.setItem' in app and 'catch { showStatus(' in app,
        "favorites storage must gracefully handle restricted storage")
# Regression guards for the primary interactions and offline navigation behavior.
for token, message in [
    ('const visibleTools = () =>', "central filtering function missing"),
    ('searchable(tool).includes(query)', "search must inspect normalized tool data"),
    ('categoryValue(tool) !== els.category.value', "category filter must be applied"),
    ('opsecValue(tool) !== els.opsec.value', "OPSEC filter must be applied"),
    ('!toolMarkers(tool).includes(els.marker.value)', "marker filter must be applied"),
    ('favoritesOnly && !favorites.has(tool.id)', "favorites-only filtering must be applied"),
    ('els.list.addEventListener("click"', "delegated tool-list interaction handler missing"),
    ('data-favorite=', "tool cards must expose favorite controls"),
    ('data-details=', "tool cards must expose details controls"),
    ('els.dialog.showModal()', "details must use the native modal dialog when available"),
]:
    require(token in app, message)

require('request.method !== "GET"' in worker,
        "service worker must not intercept non-GET requests")
require('if (url.origin !== self.location.origin) return;' in worker,
        "service worker must leave cross-origin requests alone")
require('request.mode === "navigate"' in worker and
        'caches.match("./index.html")' in worker,
        "offline navigation must fall back to the cached app shell")
require("if (response.ok)" in worker and
        'cache.put("./index.html", copy)' in worker,
        "offline shell cache must only be replaced by a successful navigation response")
require('cache.addAll(APP_SHELL)' in worker,
        "service worker must precache its app shell")

require("@media" in css, "responsive CSS media queries missing")

# Keyboard visibility, reduced-motion preference, and semantic landmarks.
require(re.search(r':focus-visible\s*\{[^}]*outline\s*:', css) is not None,
        "keyboard focus must have a visible outline")
require("@media(prefers-reduced-motion:reduce)" in css or
        "@media (prefers-reduced-motion: reduce)" in css,
        "reduced-motion preference must disable nonessential motion")
require(re.search(r'<main\b', html) is not None and
        re.search(r'<header\b', html) is not None and
        re.search(r'<footer\b', html) is not None,
        "page must expose main, header, and footer landmarks")
require(re.search(r'<input\b[^>]*\baria-label=', html) is not None,
        "search input must have an accessible name")
require(re.search(r'<button\b[^>]*\baria-label=', html) is not None,
        "icon-only or ambiguous buttons must have an accessible name")
require('aria-pressed="false"' in html,
        "toggle button must expose its initial pressed state")
require('type="button"' in html,
        "non-submit controls must declare button type explicitly")

print(f"Web contract checks passed: {len(app_ids)} DOM selectors, "
      f"{len(assets)} offline assets, security/accessibility/loading contracts.")
