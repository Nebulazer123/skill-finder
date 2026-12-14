"""Stable Markdown rendering and reproducible run bundles."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


def _json_text(value: object) -> str:
    return json.dumps(value, indent=2, sort_keys=True) + "\n"


def _jsonl_text(values: list[dict]) -> str:
    return "".join(
        json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n"
        for value in values
    )


@dataclass(frozen=True)
class RecommendationReport:
    recommendation: str
    install_command: str | None = ""  # None means the tool is already available.
    install_command_verified: bool = False
    confidence_rationale: str = ""
    near_miss: str = ""
    unresolved_lines: tuple[str, ...] = ()

    def render(self) -> str:
        sections = ["# Recommendation", self.recommendation]
        if self.near_miss:
            sections.extend(["## When to choose the alternative", self.near_miss])
        if self.confidence_rationale:
            sections.extend(["## Why", self.confidence_rationale])
        if self.unresolved_lines:
            sections.extend(["## Still unverified", "\n".join(f"- {x}" for x in self.unresolved_lines)])
        command = (self.install_command or "").strip()
        if self.install_command is None:
            sections.append("No installation needed.")
        elif command and self.install_command_verified:
            sections.extend(["## Setup", f"`{command}`"])
        else:
            sections.append("Install command: not verified")
        return "\n\n".join(sections).rstrip() + "\n"


def write_run_bundle(
    output_dir: Path,
    *,
    run: dict,
    capabilities: dict,
    attempts: list[dict],
    records: list[dict],
    candidates: list[dict],
    report: str,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "run.json": _json_text(run),
        "capabilities.json": _json_text(capabilities),
        "route-attempts.jsonl": _jsonl_text(attempts),
        "evidence.jsonl": _jsonl_text(records),
        "candidates.json": _json_text(candidates),
        "report.md": report,
    }
    for name, content in files.items():
        (output_dir / name).write_text(content, encoding="utf-8")
