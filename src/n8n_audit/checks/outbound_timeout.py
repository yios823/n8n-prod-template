"""outbound_http_has_timeout: every HTTP Request node has a non-zero timeout.

Without a timeout, a slow/unresponsive upstream can hang the executor.
"""

from __future__ import annotations

from typing import Iterable

from ..issue import Issue

HTTP_NODE_TYPES = {
    "n8n-nodes-base.httpRequest",
    "n8n-nodes-base.webhook",
}


def _timeout_value(params: dict) -> int | None:
    """n8n stores HTTP timeout under parameters.options.timeout (in ms)."""
    options = params.get("options", {}) or {}
    raw = options.get("timeout")
    if raw is None:
        return None
    try:
        return int(raw)
    except (TypeError, ValueError):
        return None


def check(workflow: dict) -> Iterable[Issue]:
    for node in workflow.get("nodes", []) or []:
        if node.get("type") not in HTTP_NODE_TYPES:
            continue
        if node.get("type") == "n8n-nodes-base.webhook":
            continue  # webhook is inbound
        timeout = _timeout_value(node.get("parameters", {}) or {})
        if timeout is None or timeout <= 0:
            yield Issue(
                check="outbound_http_has_timeout",
                severity="warn",
                message=(
                    "HTTP Request has no timeout — a slow upstream can "
                    "hang the executor"
                ),
                node=node.get("name", "(unnamed)"),
            )
