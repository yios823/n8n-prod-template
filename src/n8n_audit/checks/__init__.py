"""Each check is a callable: (workflow_dict) -> Iterable[Issue].

Register new checks by adding their module to ALL_CHECKS below.
"""

from __future__ import annotations

from typing import Callable, Iterable

from ..issue import Issue
from . import (
    error_trigger,
    hardcoded_credentials,
    kill_switch,
    outbound_timeout,
    unbounded_retry,
)

Check = Callable[[dict], Iterable[Issue]]

ALL_CHECKS: list[Check] = [
    error_trigger.check,
    kill_switch.check,
    hardcoded_credentials.check,
    unbounded_retry.check,
    outbound_timeout.check,
]
