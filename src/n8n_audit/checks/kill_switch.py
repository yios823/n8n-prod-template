"""kill_switch_present: outbound-action flows gate on a controllable signal.

Heuristic:
  * Skip flows that ARE error handlers (they have an errorTrigger node).
  * Skip synchronous request/response flows (webhook + respondToWebhook):
    a kill switch makes no sense for an inbound API endpoint that is
    expected to respond on every call; you disable the route instead.
  * For every other flow that performs outbound actions, require a node
    whose name or condition references a kill / pause / enabled toggle.
"""

from __future__ import annotations

from typing import Iterable

from ..issue import Issue

OUTBOUND_NODE_TYPES = {
    "n8n-nodes-base.twilio",
    "n8n-nodes-base.gmail",
    "n8n-nodes-base.sendGrid",
    "n8n-nodes-base.slack",
    "n8n-nodes-base.httpRequest",
}

KILL_SWITCH_HINTS = (
    "kill",
    "killswitch",
    "kill_switch",
    "pause",
    "enabled?",
    "active?",
    "is_active",
    "send_enabled",
)


def _is_error_handler(nodes: list[dict]) -> bool:
    return any(n.get("type") == "n8n-nodes-base.errorTrigger" for n in nodes)


def _is_sync_webhook_flow(nodes: list[dict]) -> bool:
    has_webhook = any(n.get("type") == "n8n-nodes-base.webhook" for n in nodes)
    has_responder = any(
        n.get("type") == "n8n-nodes-base.respondToWebhook" for n in nodes
    )
    return has_webhook and has_responder


def _is_outbound_flow(nodes: list[dict]) -> bool:
    return any(n.get("type") in OUTBOUND_NODE_TYPES for n in nodes)


def _has_kill_switch_node(nodes: list[dict]) -> bool:
    for n in nodes:
        name = (n.get("name") or "").lower()
        if any(h in name for h in KILL_SWITCH_HINTS):
            return True
        if n.get("type") == "n8n-nodes-base.if":
            cond = str(n.get("parameters", {})).lower()
            if any(h in cond for h in KILL_SWITCH_HINTS):
                return True
    return False


def check(workflow: dict) -> Iterable[Issue]:
    nodes = workflow.get("nodes", []) or []
    if _is_error_handler(nodes):
        return
    if _is_sync_webhook_flow(nodes):
        return
    if not _is_outbound_flow(nodes):
        return
    if not _has_kill_switch_node(nodes):
        yield Issue(
            check="kill_switch_present",
            severity="warn",
            message=(
                "no kill-switch gate — outbound sends cannot be paused "
                "without disabling the workflow"
            ),
        )
