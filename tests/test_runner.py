"""Test the runner against the shipped workflow fixtures."""

from __future__ import annotations

from pathlib import Path

from n8n_audit.runner import audit_path

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_good_workflows_pass():
    reports = audit_path(REPO_ROOT / "workflows" / "good")
    for r in reports:
        assert not r.has_errors, f"{r.path} should have no errors, got {r.issues}"


def test_bad_workflow_fails():
    reports = audit_path(REPO_ROOT / "workflows" / "bad" / "no-error-handler.json")
    assert len(reports) == 1
    r = reports[0]
    assert r.has_errors, f"expected errors, got {r.issues}"
    checks = {i.check for i in r.issues}
    # we expect at least: error_trigger missing + hardcoded creds
    assert "error_trigger_present" in checks
    assert "no_hardcoded_credentials" in checks
