"""no_hardcoded_credentials: scan node parameters for literal-looking secrets.

Heuristic: parameter values that look like API keys, tokens, or bearer headers.
Real credentials in n8n live in the credential store and are referenced by id;
node parameters should never carry the literal value.
"""

from __future__ import annotations

import re
from typing import Iterable

from ..issue import Issue

# Patterns that strongly suggest a literal secret was pasted into a node param.
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{20,}"),                 # OpenAI-style
    re.compile(r"sk_(live|test)_[A-Za-z0-9]{20,}"),     # Stripe-style
    re.compile(r"AKIA[0-9A-Z]{16}"),                    # AWS access key
    re.compile(r"AC[A-Za-z0-9]{32}"),                   # Twilio Account SID
    re.compile(r"SK[A-Za-z0-9]{32}"),                   # Twilio API key
    re.compile(r"ghp_[A-Za-z0-9]{30,}"),                # GitHub PAT
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),        # Slack token
    re.compile(r"(?i)bearer\s+[A-Za-z0-9._\-]{20,}"),   # Bearer header literal
]


def _walk(value, path: str = ""):
    """Yield (json_path, scalar_value) for every leaf string in a JSON tree."""
    if isinstance(value, dict):
        for k, v in value.items():
            yield from _walk(v, f"{path}.{k}" if path else k)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from _walk(v, f"{path}[{i}]")
    elif isinstance(value, str):
        yield path, value


def check(workflow: dict) -> Iterable[Issue]:
    for node in workflow.get("nodes", []) or []:
        params = node.get("parameters", {}) or {}
        node_name = node.get("name", "(unnamed)")
        for path, value in _walk(params):
            for pat in SECRET_PATTERNS:
                if pat.search(value):
                    yield Issue(
                        check="no_hardcoded_credentials",
                        severity="warn",
                        message=(
                            f"likely hardcoded credential at {path!s} "
                            f"(matches {pat.pattern})"
                        ),
                        node=node_name,
                    )
                    break  # one issue per param is enough
