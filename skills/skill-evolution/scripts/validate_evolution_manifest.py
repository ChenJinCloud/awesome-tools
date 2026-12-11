#!/usr/bin/env python3
"""Validate a skill-evolution manifest without making network or filesystem changes."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


LEVELS = {"D0": 0, "D1": 1, "D2": 2, "D3": 3}
FORBIDDEN_KEY_PARTS = ("api_key", "apikey", "password", "passwd", "cookie", "secret", "access_token")


def walk_keys(value, path=""):
    if isinstance(value, dict):
        for key, child in value.items():
            current = f"{path}.{key}" if path else key
            yield current, key.lower()
            yield from walk_keys(child, current)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk_keys(child, f"{path}[{index}]")


def require(mapping, key, errors, path):
    if not isinstance(mapping, dict) or key not in mapping:
        errors.append(f"missing {path}.{key}")
        return None
    return mapping[key]


def validate(data):
    errors = []
    if not isinstance(data, dict):
        return ["manifest must be a JSON object"]

    for key, lowered in walk_keys(data):
        if any(part in lowered for part in FORBIDDEN_KEY_PARTS):
            errors.append(f"sensitive-looking field is not allowed: {key}")

    for key in ("skill", "iteration", "change_family", "quality", "dependency", "replay", "decision"):
        require(data, key, errors, "manifest")

    decision = data.get("decision")
    if decision not in {"keep", "revert", "checkpoint"}:
        errors.append("manifest.decision must be keep, revert, or checkpoint")

    quality = data.get("quality", {})
    dependency = data.get("dependency", {})
    replay = data.get("replay", {})
    before = require(dependency, "model_level_before", errors, "manifest.dependency")
    after = require(dependency, "model_level_after", errors, "manifest.dependency")
    if before not in LEVELS:
        errors.append("dependency.model_level_before must be D0, D1, D2, or D3")
    if after not in LEVELS:
        errors.append("dependency.model_level_after must be D0, D1, D2, or D3")

    for key in ("model_decision_points_before", "model_decision_points_after"):
        value = dependency.get(key)
        if not isinstance(value, int) or value < 0:
            errors.append(f"dependency.{key} must be a non-negative integer")

    for key in ("deterministic_coverage_before", "deterministic_coverage_after"):
        value = dependency.get(key)
        if not isinstance(value, (int, float)) or not 0 <= value <= 1:
            errors.append(f"dependency.{key} must be a number between 0 and 1")

    cases = replay.get("cases")
    passed = replay.get("passed")
    if not isinstance(cases, int) or cases < 1:
        errors.append("replay.cases must be a positive integer")
    if not isinstance(passed, int) or passed < 0:
        errors.append("replay.passed must be a non-negative integer")
    if isinstance(cases, int) and isinstance(passed, int) and passed > cases:
        errors.append("replay.passed cannot exceed replay.cases")

    if decision == "keep":
        if quality.get("regression") is not False:
            errors.append("keep requires quality.regression=false")
        if isinstance(cases, int) and isinstance(passed, int) and passed != cases:
            errors.append("keep requires all replay cases to pass")
        if before in LEVELS and after in LEVELS and LEVELS[after] > LEVELS[before]:
            errors.append("keep cannot increase model dependency level")
        before_points = dependency.get("model_decision_points_before")
        after_points = dependency.get("model_decision_points_after")
        if isinstance(before_points, int) and isinstance(after_points, int) and after_points > before_points:
            errors.append("keep cannot increase model decision points")

    if "evidence" in data and not isinstance(data["evidence"], list):
        errors.append("manifest.evidence must be a list when present")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"invalid manifest: {exc}", file=sys.stderr)
        return 2
    errors = validate(data)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"OK: {args.manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
