#!/usr/bin/env python3
"""Opt-in HTTP health audit for catalog URLs; never runs as part of CI."""
import argparse
import json
import ipaddress
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "tools.json"
USER_AGENT = "OSINT-Catalog-RU-link-audit/1.0 (+https://github.com/turunovmk-svg/osint-catalog-ru)"


def request_status(url, method, timeout):
    request = Request(url, method=method, headers={"User-Agent": USER_AGENT, "Range": "bytes=0-0"})
    try:
        with build_opener(SafeRedirectHandler()).open(request, timeout=timeout) as response:
            return response.status, response.geturl(), ""
    except HTTPError as exc:
        return exc.code, exc.geturl() or url, str(exc.reason or "")
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        return None, url, str(getattr(exc, "reason", exc))


def validate_target(url):
    """Reject malformed URLs and obvious local/private targets before sending a request."""
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return "invalid HTTP(S) URL"
        if parsed.username is not None or parsed.password is not None:
            return "URLs containing embedded credentials are not allowed"
        host = parsed.hostname.rstrip(".").lower()
        if host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
            return "local or internal hostname is not allowed"
        try:
            address = ipaddress.ip_address(host)
        except ValueError:
            address = None
        if address is not None and not address.is_global:
            return "non-public IP address is not allowed"
        return ""
    except ValueError:
        return "malformed URL"



class SafeRedirectHandler(HTTPRedirectHandler):
    """Prevent redirects from public URLs into obvious local/private targets."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validation_error = validate_target(newurl)
        if validation_error:
            raise URLError("blocked redirect target: " + validation_error)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def check_url(url, timeout):
    validation_error = validate_target(url)
    if validation_error:
        return {"url": url, "status": None, "ok": False, "final_url": url, "method": None, "error": validation_error}
    status, final_url, error = request_status(url, "HEAD", timeout)
    method = "HEAD"
    # Many sites block HEAD or do not implement it. A one-byte ranged GET is the fallback.
    if status in (403, 405, 501) or status is None:
        status, final_url, error = request_status(url, "GET", timeout)
        method = "GET"
    return {
        "url": url,
        "status": status,
        "ok": status is not None and 200 <= status < 400,
        "final_url": final_url,
        "method": method,
        "error": error,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=0, help="check only the first N unique URLs (0 = all)")
    parser.add_argument("--timeout", type=float, default=8.0, help="timeout per HTTP request in seconds")
    parser.add_argument("--workers", type=int, default=6, help="maximum concurrent requests")
    parser.add_argument("--fail-on-error", action="store_true", help="exit with status 1 if any URL is not reachable")
    parser.add_argument("--json", dest="json_path", help="write detailed results to a JSON file")
    args = parser.parse_args()
    if args.limit < 0 or args.timeout <= 0 or args.workers < 1:
        parser.error("--limit must be >= 0, --timeout > 0 and --workers >= 1")
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        tools = data["tools"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"ERROR: cannot read catalog: {exc}", file=sys.stderr)
        return 2

    # Duplicate URLs across categories are intentional; check each unique URL only once.
    urls = sorted({str(item.get("url", "")).strip() for item in tools if str(item.get("url", "")).strip()})
    if args.limit:
        urls = urls[:args.limit]
    print(f"Checking {len(urls)} unique URLs (records: {len(tools)}; duplicates are checked once).")
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(check_url, url, args.timeout): url for url in urls}
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            status = str(result["status"]) if result["status"] is not None else "ERR"
            marker = "OK" if result["ok"] else "FAIL"
            suffix = f" — {result['error']}" if result["error"] else ""
            print(f"[{marker:4}] {status:>3} {result['url']}{suffix}")
    results.sort(key=lambda item: item["url"])
    failed = [item for item in results if not item["ok"]]
    summary = {
        "checked_unique_urls": len(results),
        "reachable": len(results) - len(failed),
        "unreachable_or_blocked": len(failed),
        "results": results,
        "note": "A failed probe may mean rate limiting, bot protection, or a blocked HEAD/GET request; manually verify before changing catalog data.",
    }
    print(f"\nSummary: {summary['reachable']}/{len(results)} reachable; {len(failed)} failed or blocked.")
    if args.json_path:
        Path(args.json_path).write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"JSON report: {args.json_path}")
    if failed and args.fail_on_error:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
