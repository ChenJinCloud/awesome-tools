#!/usr/bin/env python3
"""Validate the deterministic part of a WeRead visual-scan manifest."""

import json
import sys
from pathlib import Path


def fail(message: str) -> int:
    print(f"INVALID: {message}", file=sys.stderr)
    return 1


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_manifest.py MANIFEST.json", file=sys.stderr)
        return 2

    path = Path(sys.argv[1])
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - report CLI input errors.
        return fail(f"cannot read JSON: {exc}")

    expected = data.get("expected_chapters")
    scanned = data.get("scanned_chapters")
    if not isinstance(expected, list) or not isinstance(scanned, list):
        return fail("expected_chapters and scanned_chapters must be arrays")

    def keys(items):
        return [(item.get("number"), item.get("title")) for item in items]

    expected_keys = keys(expected)
    scanned_keys = keys(scanned)
    if len(set(expected_keys)) != len(expected_keys):
        return fail("expected_chapters contains duplicates")
    if len(set(scanned_keys)) != len(scanned_keys):
        return fail("scanned_chapters contains duplicates")
    if expected_keys != scanned_keys:
        return fail(
            "chapter sequence/title mismatch: "
            f"expected={expected_keys!r}, scanned={scanned_keys!r}"
        )

    incomplete = []
    for item in scanned:
        required = ("title_confirmed", "reached_bottom", "row_count", "status")
        missing = [field for field in required if field not in item]
        if missing:
            return fail(
                f"chapter {item.get('number')!r} missing fields: {', '.join(missing)}"
            )
        if (
            item["status"] != "complete"
            or item["title_confirmed"] is not True
            or item["reached_bottom"] is not True
            or not isinstance(item["row_count"], int)
            or item["row_count"] <= 0
        ):
            incomplete.append(item.get("number"))

    if incomplete:
        return fail(f"incomplete chapters: {incomplete!r}")

    print(
        json.dumps(
            {
                "valid": True,
                "chapter_count": len(scanned),
                "chapters": scanned_keys,
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
