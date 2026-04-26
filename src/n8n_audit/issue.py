"""Issue record + severity enum used by every check."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Severity = Literal["error", "warn"]


@dataclass(frozen=True)
class Issue:
    check: str
    severity: Severity
    message: str
    node: str | None = None  # workflow node name, when applicable
