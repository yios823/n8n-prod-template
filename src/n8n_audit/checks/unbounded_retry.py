"""no_unbounded_retry: any node with retries enabled must set a max attempts."""

from __future__ import annotations

from typing import Iterable

from ..issue import Issue


def check(workflow: dict) -> Iterable[Issue]:
    for node in workflow.get("nodes", []) or []:
        if not node.get("retryOnFail"):
            continue
        max_tries = node.get("maxTries")
        if max_tries is None or max_tries == 0:
            yield Issue(
                check="no_unbounded_retry",
                severity="warn",
                message=(
                    "retryOnFail=true but maxTries is unset or 0 — "
                    "retries can run unbounded"
                ),
                node=node.get("name", "(unnamed)"),
            )
