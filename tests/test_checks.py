"""Per-check unit tests using inline workflow fixtures."""

from __future__ import annotations

from n8n_audit.checks import error_trigger, hardcoded_credentials, kill_switch, outbound_timeout, unbounded_retry


def test_error_trigger_missing_flagged():
    wf = {"nodes": [{"type": "n8n-nodes-base.cron"}], "settings": {}}
    issues = list(error_trigger.check(wf))
    assert len(issues) == 1
    assert issues[0].severity == "error"


def test_error_trigger_via_settings_passes():
    wf = {"nodes": [{"type": "n8n-nodes-base.cron"}], "settings": {"errorWorkflow": "handler"}}
    assert list(error_trigger.check(wf)) == []


def test_error_handler_workflow_itself_skipped():
    wf = {
        "nodes": [
            {"type": "n8n-nodes-base.errorTrigger"},
            {"type": "n8n-nodes-base.slack"},
        ],
        "settings": {},
    }
    assert list(error_trigger.check(wf)) == []


def test_kill_switch_missing_on_outbound_flow():
    wf = {
        "nodes": [
            {"name": "Pull rows", "type": "n8n-nodes-base.airtable"},
            {"name": "Send SMS", "type": "n8n-nodes-base.twilio"},
        ]
    }
    issues = list(kill_switch.check(wf))
    assert len(issues) == 1
    assert "kill" in issues[0].message.lower()


def test_kill_switch_present_via_node_name_passes():
    wf = {
        "nodes": [
            {"name": "Kill switch", "type": "n8n-nodes-base.if"},
            {"name": "Send SMS", "type": "n8n-nodes-base.twilio"},
        ]
    }
    assert list(kill_switch.check(wf)) == []


def test_kill_switch_skipped_on_pure_data_flow():
    wf = {"nodes": [{"name": "Read", "type": "n8n-nodes-base.airtable"}]}
    assert list(kill_switch.check(wf)) == []


def test_hardcoded_twilio_token_caught():
    wf = {
        "nodes": [
            {
                "name": "Send SMS",
                "type": "n8n-nodes-base.twilio",
                "parameters": {
                    "authToken": "ACEXAMPLEthisIsNotARealSID1234abcd"
                },
            }
        ]
    }
    issues = list(hardcoded_credentials.check(wf))
    assert len(issues) == 1
    assert issues[0].node == "Send SMS"


def test_hardcoded_openai_key_caught():
    wf = {
        "nodes": [
            {
                "name": "Embed",
                "type": "n8n-nodes-base.httpRequest",
                "parameters": {
                    "options": {"headers": {"Authorization": "Bearer sk-abcdefghijklmnopqrstuvwxyz1234567890"}}
                },
            }
        ]
    }
    issues = list(hardcoded_credentials.check(wf))
    assert len(issues) >= 1


def test_clean_credential_reference_passes():
    wf = {
        "nodes": [
            {
                "name": "Send SMS",
                "type": "n8n-nodes-base.twilio",
                "parameters": {"to": "+1234567890"},
                "credentials": {"twilioApi": {"id": "creds_twilio"}},
            }
        ]
    }
    assert list(hardcoded_credentials.check(wf)) == []


def test_unbounded_retry_caught():
    wf = {
        "nodes": [
            {"name": "Send SMS", "type": "n8n-nodes-base.twilio", "retryOnFail": True}
        ]
    }
    issues = list(unbounded_retry.check(wf))
    assert len(issues) == 1


def test_bounded_retry_passes():
    wf = {
        "nodes": [
            {"name": "Send SMS", "type": "n8n-nodes-base.twilio", "retryOnFail": True, "maxTries": 3}
        ]
    }
    assert list(unbounded_retry.check(wf)) == []


def test_no_retry_passes():
    wf = {"nodes": [{"name": "Send SMS", "type": "n8n-nodes-base.twilio"}]}
    assert list(unbounded_retry.check(wf)) == []


def test_http_without_timeout_flagged():
    wf = {
        "nodes": [
            {
                "name": "Upsert",
                "type": "n8n-nodes-base.httpRequest",
                "parameters": {"url": "https://api.hubapi.com/x"},
            }
        ]
    }
    issues = list(outbound_timeout.check(wf))
    assert len(issues) == 1


def test_http_with_timeout_passes():
    wf = {
        "nodes": [
            {
                "name": "Upsert",
                "type": "n8n-nodes-base.httpRequest",
                "parameters": {"url": "https://api.hubapi.com/x", "options": {"timeout": 5000}},
            }
        ]
    }
    assert list(outbound_timeout.check(wf)) == []


def test_webhook_skipped_by_timeout_check():
    wf = {"nodes": [{"name": "In", "type": "n8n-nodes-base.webhook"}]}
    assert list(outbound_timeout.check(wf)) == []
