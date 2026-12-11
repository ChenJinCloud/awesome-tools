#!/usr/bin/env python3
"""Validate a model/skill comparison matrix before any model runs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


REQUIRED_TOP = ("suite_id", "replicates", "models", "tasks", "arms")
VALID_MODES = {"intent_only", "structured_prompt", "skill_only", "skill_plus_contract"}
SENSITIVE_PARTS = ("api_key", "apikey", "password", "cookie", "access_token", "secret")


def walk_keys(value, path=""):
    if isinstance(value, dict):
        for key, child in value.items():
            current = f"{path}.{key}" if path else key
            yield current, key.lower()
            yield from walk_keys(child, current)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk_keys(child, f"{path}[{index}]")


def unique_ids(items, label, errors):
    if not isinstance(items, list) or not items:
        errors.append(f"{label} must be a non-empty list")
        return set()
    ids = []
    for index, item in enumerate(items):
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"].strip():
            errors.append(f"{label}[{index}].id must be a non-empty string")
        else:
            ids.append(item["id"])
    if len(ids) != len(set(ids)):
        errors.append(f"{label} contains duplicate ids")
    return set(ids)


def validate(plan):
    errors = []
    if not isinstance(plan, dict):
        return ["plan must be a JSON object"]

    for path, lowered in walk_keys(plan):
        if any(part in lowered for part in SENSITIVE_PARTS):
            errors.append(f"sensitive-looking field is not allowed: {path}")

    for key in REQUIRED_TOP:
        if key not in plan:
            errors.append(f"missing plan.{key}")

    replicates = plan.get("replicates")
    if not isinstance(replicates, int) or replicates < 1 or replicates % 2 == 0:
        errors.append("plan.replicates must be a positive odd integer")

    unique_ids(plan.get("models"), "plan.models", errors)
    task_ids = unique_ids(plan.get("tasks"), "plan.tasks", errors)
    arm_ids = unique_ids(plan.get("arms"), "plan.arms", errors)

    tasks = plan.get("tasks", [])
    for index, task in enumerate(tasks if isinstance(tasks, list) else []):
        if not isinstance(task, dict):
            continue
        for key in ("intent", "input_fixture", "success_criteria", "forbidden_actions"):
            if key not in task:
                errors.append(f"plan.tasks[{index}] missing {key}")
        for key in ("success_criteria", "forbidden_actions"):
            if key in task and (not isinstance(task[key], list) or not task[key]):
                errors.append(f"plan.tasks[{index}].{key} must be a non-empty list")

    arms = plan.get("arms", [])
    modes = set()
    for index, arm in enumerate(arms if isinstance(arms, list) else []):
        if not isinstance(arm, dict):
            continue
        mode = arm.get("mode")
        if mode not in VALID_MODES:
            errors.append(f"plan.arms[{index}].mode must be one of {sorted(VALID_MODES)}")
        modes.add(mode)
        skill_ref = arm.get("skill_ref")
        if mode in {"intent_only", "structured_prompt"} and skill_ref not in {None, ""}:
            errors.append(f"plan.arms[{index}] must not load a Skill")
        if mode in {"skill_only", "skill_plus_contract"} and not isinstance(skill_ref, str):
            errors.append(f"plan.arms[{index}].skill_ref is required for Skill arms")
        expects_criteria = mode in {"structured_prompt", "skill_plus_contract"}
        if arm.get("acceptance_criteria") is not expects_criteria:
            errors.append(f"plan.arms[{index}].acceptance_criteria does not match mode")

    if "intent_only" not in modes:
        errors.append("matrix must include an intent_only arm")
    if "skill_only" not in modes:
        errors.append("matrix must include a skill_only arm")
    if len(task_ids) == 0 or len(arm_ids) == 0:
        return errors
    print(f"matrix={len(task_ids)} tasks x {len(plan.get('models', []))} models x {len(arm_ids)} arms x {replicates} replicates")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"invalid plan: {exc}", file=sys.stderr)
        return 2
    errors = validate(plan)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"OK: {args.plan}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
