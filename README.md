# n8n-prod-template

Two things in one repo:

1. A **small library of n8n workflow patterns** that don't fall over in front of users — phone validation, error handling, kill switches, retries, structured logging — packaged as importable JSON exports you can drop into any n8n instance.
2. A **Python auditor** (`n8n-audit`) that reads exported workflow JSON and flags the production-readiness gaps I get hired to fix: missing error triggers, hardcoded credentials, no kill switch, unbounded retries, and so on.

Most n8n workflows in the wild look impressive in a demo and break the first time real data hits them. This repo is the boring substrate that fixes that.

## Quick start — using the audit tool

```bash
git clone https://github.com/yios823/n8n-prod-template
cd n8n-prod-template
make setup
make audit                 # audits every JSON under workflows/
make audit FILE=path/to/your/workflow.json
```

Sample output:

```
$ make audit
workflows/good/error-handler.json           ✓ pass (0 issues)
workflows/good/lead-validate-upsert.json    ✓ pass (0 issues)
workflows/good/sms-outreach.json            ✓ pass (0 issues)
workflows/bad/no-error-handler.json         ✗ fail (4 issues)
  [error] error_trigger_present: no Error Trigger workflow connected — silent failures will not surface
  [warn]  kill_switch_present: no kill-switch gate — outbound sends cannot be paused without disabling the workflow
  [warn]  no_hardcoded_credentials: likely hardcoded credential at authToken (matches AC[A-Za-z0-9]{32}) — node 'Send SMS'
  [warn]  no_unbounded_retry: retryOnFail=true but maxTries is unset or 0 — retries can run unbounded — node 'Send SMS'
```

The same `n8n-audit` runs in CI on every PR (`.github/workflows/audit.yml`). Bring your own workflows by dropping their JSON exports into `workflows/`.

## Patterns shipped under `workflows/good/`

| File | What it shows |
|---|---|
| `sms-outreach.json` | Twilio + Airtable SMS pipeline with phone validation at the source, kill-switch gate, error trigger wiring, per-send Airtable log row |
| `lead-validate-upsert.json` | Webhook → email/phone validation → CRM upsert (HubSpot pattern), with rejection branch + structured error response |
| `error-handler.json` | Reusable error-trigger workflow that any other flow can target — Slack alert with execution payload + a row in the failures Airtable |

`workflows/bad/` contains the same flows with the production guardrails removed, used by the audit's regression tests.

## What the audit checks

Each check has a clear severity (`error` blocks merge in CI, `warn` is informational):

- `error_trigger_present` — flow has an Error Trigger node connected, or a top-level errorWorkflow setting
- `kill_switch_present` — outbound-action flows gate on a controllable signal (Airtable toggle, Redis flag, env var)
- `no_hardcoded_credentials` — credentials reference n8n credential store IDs, not literal API keys / tokens
- `no_unbounded_retry` — HTTP / webhook nodes with retries set a max attempts and a timeout
- `no_duplicate_workflow_names` — across all workflows in the repo
- `outbound_http_has_timeout` — every HTTP Request node has a non-zero timeout

Add your own checks under `src/n8n_audit/checks/` (see existing checks for the pattern — each is a small function that takes a parsed workflow dict and yields `Issue` records).

## Why this exists

I've audited a fair number of n8n setups. The same six issues come up almost every time. Instead of writing the same fix from scratch on each engagement, I keep the working patterns here and ship the auditor so the gaps surface before deployment, not after.

## License

MIT. Use the patterns however you like.
