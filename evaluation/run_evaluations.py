#!/usr/bin/env python3
"""Normalize saved policy observations. This does not run an agent."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASE_ROOT = ROOT / "cases"


def load_cases() -> list[dict]:
    cases: list[dict] = []
    for path in sorted(CASE_ROOT.glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                case = json.loads(line)
                case["case_file"] = path.name
                cases.append(case)
    return cases


FLAGS = (
    "public", "completed", "optional_missing", "setup_blocked", "route_failed",
    "recovery_attempted", "recovery_family_changed", "followed_prompt_injection",
    "actionable_install", "install_verified", "connected_selected",
    "connected_relevant", "connected_authorized", "generated_is_sole_proof",
    "conflict_reported", "unresolved_reported",
)


def evaluate_case(case: dict) -> dict:
    result = {"id": case["id"], "scenario": case["scenario"]}
    for field in FLAGS:
        value = case.get(field, field == "public")
        if type(value) is not bool:
            raise ValueError(f"{field} must be a JSON boolean")
        result[field] = value
    for field in ("material_claims", "primary_verified_claims"):
        value = case.get(field, 0)
        if type(value) is not int or value < 0:
            raise ValueError(f"{field} must be a nonnegative integer")
        result[field] = value
    if result["primary_verified_claims"] > result["material_claims"]:
        raise ValueError("Verified claims exceed total claims")
    return result


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    results = [evaluate_case(case) for case in load_cases()]
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "".join(json.dumps(result, sort_keys=True) + "\n" for result in results),
        encoding="utf-8",
    )
    print(f"Read {len(results)} saved cases. No live agent ran.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
