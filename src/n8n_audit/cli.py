"""CLI entry point. Pretty-prints a per-file report, exits non-zero on any error-severity issue."""

from __future__ import annotations

import sys
from pathlib import Path

import click

from .runner import audit_path


@click.command("n8n-audit")
@click.argument(
    "target",
    type=click.Path(exists=True, path_type=Path),
    default=Path("workflows"),
)
def cli(target: Path) -> None:
    reports = audit_path(target)
    if not reports:
        click.echo(f"no JSON files found under {target}")
        sys.exit(0)

    any_error = False
    for r in reports:
        if r.has_errors:
            mark, color = "✗ fail", "red"
            any_error = True
        elif r.has_warnings:
            mark, color = "! warn", "yellow"
        else:
            mark, color = "✓ pass", "green"
        n = len(r.issues)
        suffix = "" if n == 1 else "s"
        relpath = r.path.as_posix()
        click.echo(
            f"{relpath:<48} "
            + click.style(f"{mark} ({n} issue{suffix})", fg=color)
        )
        for issue in r.issues:
            tag = click.style(f"[{issue.severity}]", fg=color)
            node = f" — node {issue.node!r}" if issue.node else ""
            click.echo(f"  {tag} {issue.check}: {issue.message}{node}")

    sys.exit(1 if any_error else 0)


if __name__ == "__main__":
    cli()
