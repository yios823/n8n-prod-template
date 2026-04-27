# Rules for Claude Code working on this repo

## What this project is

Two things: (1) a small library of n8n workflow JSON exports under `workflows/good/` showing the patterns that don't fall over in production, and (2) `n8n-audit`, a Python tool that reads exported workflow JSON and flags production-readiness gaps. Read `README.md` before changing anything.

## Hard invariants (don't break these)

- **Every check is a single small function.** Signature: `check(workflow: dict) -> Iterable[Issue]`. Lives under `src/n8n_audit/checks/`. Pure — no I/O, no globals.
- **Every check is registered in `ALL_CHECKS`** at `src/n8n_audit/checks/__init__.py`. If it's not registered, the runner doesn't see it.
- **Every check has at least one passing fixture and one failing fixture.** Passing → exercised by `workflows/good/*.json`. Failing → exercised by `workflows/bad/*.json` plus an inline-dict unit test in `tests/test_checks.py`.
- **`error` severity blocks CI.** `warn` is informational. Pick deliberately — most checks should be `warn` unless missing the thing genuinely creates incidents.
- **Issues carry `node` when the problem is local to a single node.** Skip `node` only when the issue is workflow-global (e.g. missing error trigger).

## Layout

- `src/n8n_audit/`
  - `checks/` — one file per check; `__init__.py` registers them in `ALL_CHECKS`
  - `runner.py` — walks file/dir, returns `FileReport` per JSON
  - `cli.py` — Click CLI; exits non-zero if any `error`-severity issue found
  - `issue.py` — `Issue` dataclass + `Severity` literal
- `workflows/good/` — passing fixtures (must pass `make audit`)
- `workflows/bad/` — failing fixtures (must produce errors that CI inverts)
- `tests/` — pytest; `test_checks.py` (per-check) + `test_runner.py` (integration)
- `.github/workflows/audit.yml` — CI: pytest → audit good/ (expect pass) → audit bad/ (expect fail; `if` block inverts exit code)

## Code style

- Line length 100 (`pyproject.toml`, ruff target). Flake8 79 default is IDE noise — ignore.
- Type hints on every public function; `from __future__ import annotations` everywhere.
- No external deps inside checks. Pure dict-walking only — keeps them fast and testable.

## When adding a new check

1. Create `src/n8n_audit/checks/your_check.py` with a `check()` function yielding `Issue` records.
2. Register it in `src/n8n_audit/checks/__init__.py:ALL_CHECKS`.
3. Add inline-dict unit tests in `tests/test_checks.py` (pass case + fail case at minimum).
4. Add a JSON fixture under `workflows/bad/` if it surfaces a new failure shape.
5. Run `make audit` against `workflows/good/` — must still pass clean (zero errors).

## When updating regex-based checks

`hardcoded_credentials.py` deliberately uses permissive patterns (e.g. `AC[A-Za-z0-9]{32}`, not strict hex) so synthetic fixtures pass GitHub's push-protection without disabling the auditor. Don't tighten the regex without a corresponding fixture update.
