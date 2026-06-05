"""
care_validator.display
~~~~~~~~~~~~~~~~~~~~~~
Rich terminal rendering for CARE validation reports.
"""

from __future__ import annotations

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.rule import Rule
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import box

from care_validator.validator import ValidationReport, ItemResult

console = Console()


def _status_style(score: int) -> tuple[str, str]:
    """Return (symbol, colour) for a given score."""
    return {2: ("✓", "green"), 1: ("◑", "yellow"), 0: ("✗", "red")}.get(score, ("?", "dim"))


def render_report(report: ValidationReport) -> None:
    """Print the full validation report to the terminal."""
    console.print()
    console.print(
        Panel.fit(
            "[bold cyan]CARE Checklist Validator[/bold cyan]  "
            "[dim]— CARE 2013 Compliance Report[/dim]",
            box=box.DOUBLE, border_style="cyan", padding=(0, 2),
        )
    )
    console.print()

    # Score summary
    grade_colours = {
        "Excellent": "bold green",
        "Good": "green",
        "Satisfactory": "yellow",
        "Needs Improvement": "orange1",
        "Substantially Incomplete": "bold red",
    }
    grade_colour = grade_colours.get(report.grade, "white")

    console.print(
        Panel(
            f"[bold]Score:[/bold] {report.total_score} / {report.max_score}  "
            f"([{grade_colour}]{report.completion_pct:.1f}%[/{grade_colour}])  "
            f"— [{grade_colour}]{report.grade}[/{grade_colour}]\n\n"
            f"[dim]{report.overall_comments}[/dim]",
            title="[bold]Overall Assessment[/bold]",
            border_style="cyan",
            padding=(1, 2),
        )
    )
    console.print()

    # Per-item table
    console.print(Rule("[bold cyan]Item-by-Item Results[/bold cyan]", style="cyan"))
    console.print()

    tbl = Table(
        box=box.SIMPLE_HEAVY, show_header=True,
        header_style="bold white", expand=True,
    )
    tbl.add_column("#",       width=3,  justify="center")
    tbl.add_column("Section", min_width=20)
    tbl.add_column("Status",  width=8,  justify="center")
    tbl.add_column("Comments",  min_width=35)
    tbl.add_column("Suggestion", min_width=35)

    for r in report.results:
        sym, col = _status_style(r.score)
        req_tag = "" if r.item.required else " [dim](optional)[/dim]"
        tbl.add_row(
            str(r.item.number),
            f"{r.item.section}{req_tag}",
            f"[{col}]{sym}[/{col}]",
            r.comments or "[dim]—[/dim]",
            r.suggestions or "[dim green]None needed[/dim green]",
        )

    console.print(tbl)

    # Summary lists
    if report.missing_items:
        console.print()
        console.print(Rule("[bold red]Missing Items[/bold red]", style="red"))
        for r in report.missing_items:
            console.print(f"  [red]✗ {r.item.number}. {r.item.section}[/red]")
            if r.suggestions:
                console.print(f"    [dim]{r.suggestions}[/dim]")

    if report.partial_items:
        console.print()
        console.print(Rule("[bold yellow]Partially Present[/bold yellow]", style="yellow"))
        for r in report.partial_items:
            console.print(f"  [yellow]◑ {r.item.number}. {r.item.section}[/yellow]")
            if r.suggestions:
                console.print(f"    [dim]{r.suggestions}[/dim]")

    console.print()
    console.print(
        "[dim]Reference: Gagnier et al. J Clin Epidemiol. 2014;67(1):46-51[/dim]"
    )
    console.print()


def render_markdown(report: ValidationReport) -> str:
    """Render the report as a Markdown string for export."""
    lines: list[str] = []
    lines.append("# CARE 2013 Checklist Validation Report\n")
    lines.append(
        f"**Score:** {report.total_score} / {report.max_score} "
        f"({report.completion_pct:.1f}%) — **{report.grade}**\n"
    )
    lines.append(f"**Overall Assessment:** {report.overall_comments}\n")
    lines.append("---\n")
    lines.append("## Item-by-Item Results\n")
    lines.append("| # | Section | Status | Score | Comments | Suggestion |")
    lines.append("|---|---------|--------|-------|----------|------------|")

    for r in report.results:
        sym = {2: "✓ Present", 1: "◑ Partial", 0: "✗ Missing"}.get(r.score, "? Unclear")
        req = "" if r.item.required else " *(optional)*"
        lines.append(
            f"| {r.item.number} | {r.item.section}{req} | {sym} | {r.score}/2 "
            f"| {r.comments} | {r.suggestions or '—'} |"
        )

    lines.append("\n---")
    lines.append("## Priority Actions\n")

    missing = report.missing_items
    partial = report.partial_items

    if missing:
        lines.append("### ✗ Missing (address these first)\n")
        for r in missing:
            lines.append(f"- **{r.item.number}. {r.item.section}**: {r.suggestions}")

    if partial:
        lines.append("\n### ◑ Partially Present (strengthen these)\n")
        for r in partial:
            lines.append(f"- **{r.item.number}. {r.item.section}**: {r.suggestions}")

    lines.append("\n---")
    lines.append(
        "*Generated by [care-validator](https://github.com/your-username/care-validator) "
        "· Reference: Gagnier et al. J Clin Epidemiol. 2014;67(1):46-51*"
    )
    return "\n".join(lines)


def spinner(message: str) -> Progress:
    """Return a rich spinner progress context for use with `with`."""
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
        console=console,
    )
