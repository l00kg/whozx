"""Typer CLI entrypoint for domain report queries."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated

import typer
from rich.console import Console

from whozx.config import (
    DEFAULT_RETRY_COUNT,
    DEFAULT_RETRY_DELAY_SECONDS,
    MAX_RETRY_COUNT,
    MAX_RETRY_DELAY_SECONDS,
)
from whozx.errors import WhozxError
from whozx.formatters import format_json_report, render_text_report
from whozx.input_parser import read_raw_input
from whozx.models import QueryInput
from whozx.report import build_domain_report, report_exit_code

app = typer.Typer(add_completion=False, no_args_is_help=False)


@app.command(name="")
def query(
    domain: Annotated[
        str | None,
        typer.Argument(help="Domain or subdomain to query.", show_default=False),
    ] = None,
    json_output: Annotated[
        bool,
        typer.Option("--json", "-j", help="Output report as JSON."),
    ] = False,
    resolver: Annotated[
        str | None,
        typer.Option(
            "--resolver",
            "-r",
            help="DNS resolver override in format [ip/hostname][:port].",
        ),
    ] = None,
    retry: Annotated[
        int,
        typer.Option(
            "--retry",
            min=0,
            max=MAX_RETRY_COUNT,
            help="Retry count for timeouts.",
        ),
    ] = DEFAULT_RETRY_COUNT,
    retry_delay: Annotated[
        float,
        typer.Option(
            "--retry-delay",
            min=0.0,
            max=MAX_RETRY_DELAY_SECONDS,
            help="Retry delay in seconds.",
        ),
    ] = DEFAULT_RETRY_DELAY_SECONDS,
) -> None:
    """Query DNS and RDAP data for one domain."""

    console = Console()

    try:
        raw_input, source = read_raw_input(domain)
        query_input = QueryInput(
            raw_input=raw_input,
            input_source=source,
            json_output=json_output,
            dns_server_raw=resolver or "",
            retry_count=retry,
            retry_delay_seconds=retry_delay,
            requested_at_utc=datetime.now(UTC),
        )
        report = build_domain_report(query_input)

        if json_output:
            typer.echo(format_json_report(report))
        else:
            render_text_report(console, report)

        raise typer.Exit(code=report_exit_code(report))
    except WhozxError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=exc.exit_code) from exc
    except typer.Exit:
        raise
    except Exception as exc:  # pragma: no cover - safety net
        console.print(f"[red]Unexpected error: {exc}[/red]")
        raise typer.Exit(code=1) from exc


def run() -> None:
    """Invoke CLI app."""

    app()
