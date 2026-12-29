#!/usr/bin/env python3
"""Keep README coverage figures and catalog metadata synchronized."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "tools.json"
README_FILE = ROOT / "README.md"


def main():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    records = data["tools"]
    actual = sum(bool(str(item.get("descriptionRuSpecific") or "").strip()) for item in records)
    declared = data.get("metadata", {}).get("specificRussianDescriptionCount")
    if declared != actual:
        raise SystemExit(
            f"Catalog metadata count is stale: declared {declared!r}, actual {actual}"
        )

    percent = f"{actual / len(records) * 100:.1f}".replace(".", ",") if records else "0,0"
    expected = f"Для **{actual} из {len(records)} записей ({percent}%)**"
    readme = README_FILE.read_text(encoding="utf-8")
    matches = re.findall(r"Для \*\*\d+ из \d+ записей \(\d+,\d+%\)\*\*", readme)
    if len(matches) != 1:
        raise SystemExit(
            f"README must contain exactly one Russian explanation coverage line; found {len(matches)}"
        )
    if matches[0] != expected:
        raise SystemExit(
            "README coverage is stale: "
            f"expected {expected!r}, found {matches[0]!r}"
        )
    print(f"Documentation coverage synchronized: {actual}/{len(records)} ({percent}%).")


if __name__ == "__main__":
    main()
