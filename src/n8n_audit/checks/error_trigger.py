"""error_trigger_present: flow has an Error Trigger node OR a top-level errorWorkflow."""

from __future__ import annotations

from typing import Iterable

from ..issue import Issue


def check(workflow: dict) -> Iterable[Issue]:
    nodes = workflow.get("nodes", []) or []
    settings = workflow.get("settings", {}) or {}

    has_error_trigger = any(
        n.get("type") == "n8n-nodes-base.errorTrigger" for n in nodes
    )
    has_global_error_wf = bool(settings.get("errorWorkflow"))

    # If the flow itself IS an error-handler, this check doesn't apply.
    is_error_handler = has_error_trigger and len(nodes) <= 5

    if is_error_handler:
        return

    if not (has_error_trigger or has_global_error_wf):
        yield Issue(
            check="error_trigger_present",
            severity="error",
            message=(
                "no Error Trigger workflow connected — silent failures "
                "will not surface"
            ),
        )
