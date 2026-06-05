"""
care_validator.cli
~~~~~~~~~~~~~~~~~~
CLI entry point for care-validator.

Usage:
    care-validator manuscript.txt
    care-validator manuscript.txt --export report.md
    care-validator --list-items
    echo "..." | care-validator -
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console

from care_validator.checklist import CARE_CHECKLIST
from care_validator.validator import validate, CAREValidatorError, MAX_MANUSCRIPT_CHARS
from care_validator.display import render_report, render_markdown, console

# Maximum file size accepted (bytes) — prevents accidental huge uploads
MAX_FILE_BYTES = 2 * 1024 * 1024   # 2 MB


@click.command(name="care-validator")
@click.argument("manuscript", type=click.Path(allow_dash=True), required=False)
@click.option("--export", "-e",
              type=click.Path(dir_okay=False, writable=True),
              default=None,
              help="Export full report to a Markdown file.")
@click.option("--list-items", is_flag=True, default=False,
              help="Print all 13 CARE checklist items and exit.")
def cli(
    manuscript: Optional[str],
    export: Optional[str],
    list_items: bool,
) -> None:
    """
    Validate a case report draft against the CARE 2013 checklist.

    MANUSCRIPT can be a file path or '-' to read from stdin.

    Requires ANTHROPIC_API_KEY environment variable.

    \b
    Examples:
      care-validator manuscript.txt
      care-validator manuscript.txt --export report.md
      cat draft.txt | care-validator -
      care-validator --list-items
    """

    # ── --list-items shortcut ─────────────────────────────────────────────
    if list_items:
        console.print()
        console.print("[bold cyan]CARE 2013 Checklist — 13 Items[/bold cyan]\n")
        for item in CARE_CHECKLIST:
            req = "" if item.required else " [dim](optional)[/dim]"
            console.print(f"  [bold]{item.number:2d}. {item.section}[/bold]{req}")
            console.print(f"      [dim]{item.description}[/dim]")
            console.print()
        raise SystemExit(0)

    # ── Require manuscript argument ───────────────────────────────────────
    if not manuscript:
        click.echo(
            "ERROR: Please provide a manuscript file or '-' for stdin.\n"
            "Usage: care-validator <manuscript.txt> [--export report.md]\n"
            "       care-validator --list-items",
            err=True,
        )
        raise SystemExit(1)

    # ── Read manuscript text ──────────────────────────────────────────────
    if manuscript == "-":
        text = sys.stdin.read()
    else:
        path = Path(manuscript)
        if not path.exists():
            console.print(f"[red]ERROR:[/red] File not found: '{manuscript}'")
            raise SystemExit(1)
        if not path.is_file():
            console.print(f"[red]ERROR:[/red] '{manuscript}' is not a file.")
            raise SystemExit(1)

        file_size = path.stat().st_size
        if file_size > MAX_FILE_BYTES:
            console.print(
                f"[red]ERROR:[/red] File is too large ({file_size:,} bytes). "
                f"Maximum is {MAX_FILE_BYTES:,} bytes (2 MB)."
            )
            raise SystemExit(1)

        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            try:
                text = path.read_text(encoding="latin-1")
            except Exception as exc:
                console.print(f"[red]ERROR:[/red] Cannot read file: {exc}")
                raise SystemExit(1)
        except OSError as exc:
            console.print(f"[red]ERROR:[/red] Cannot read file: {exc}")
            raise SystemExit(1)

    if not text.strip():
        console.print("[red]ERROR:[/red] Manuscript text is empty.")
        raise SystemExit(1)

    char_count = len(text)
    if char_count > MAX_MANUSCRIPT_CHARS:
        console.print(
            f"[yellow]⚠ Manuscript is long ({char_count:,} chars). "
            f"Only the first {MAX_MANUSCRIPT_CHARS:,} characters will be analysed.[/yellow]"
        )

    # ── Call the API ──────────────────────────────────────────────────────
    console.print()
    console.print(
        f"[dim]Analysing manuscript ({min(char_count, MAX_MANUSCRIPT_CHARS):,} chars) "
        f"against CARE 2013 checklist…[/dim]"
    )
    console.print()

    try:
        report = validate(text)
    except CAREValidatorError as exc:
        console.print(f"[red]ERROR:[/red] {exc}")
        raise SystemExit(1)

    # ── Render ────────────────────────────────────────────────────────────
    render_report(report)

    if export:
        md = render_markdown(report)
        try:
            Path(export).write_text(md, encoding="utf-8")
            console.print(f"[green]✓[/green] Report exported to [bold]{export}[/bold]")
        except OSError as exc:
            console.print(f"[red]ERROR exporting report:[/red] {exc}")
            raise SystemExit(1)


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
