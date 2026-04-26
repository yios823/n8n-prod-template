"""Audit a single workflow file or every JSON file under a directory."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .checks import ALL_CHECKS
from .issue import Issue


@dataclass
class FileReport:
    path: Path
    issues: list[Issue]

    @property
    def has_errors(self) -> bool:
        return any(i.severity == "error" for i in self.issues)

    @property
    def has_warnings(self) -> bool:
        return any(i.severity == "warn" for i in self.issues)


def audit_workflow(workflow: dict) -> list[Issue]:
    out: list[Issue] = []
    for check in ALL_CHECKS:
        out.extend(check(workflow))
    return out


def audit_file(path: Path) -> FileReport:
    workflow = json.loads(path.read_text(encoding="utf-8"))
    return FileReport(path=path, issues=audit_workflow(workflow))


def audit_path(target: Path) -> list[FileReport]:
    if target.is_file():
        return [audit_file(target)]
    files = sorted(target.glob("**/*.json"))
    return [audit_file(f) for f in files]
