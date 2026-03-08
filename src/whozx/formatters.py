"""Rendering helpers for text and JSON output."""

from __future__ import annotations

from rich.console import Console
from rich.table import Table
from rich.text import Text

from whozx.config import EMPTY_PLACEHOLDER
from whozx.models import DomainReportOutput, report_to_json


def render_text_report(console: Console, report: DomainReportOutput) -> None:
    """Render the domain report in colorized text mode."""

    console.print("Domain/Query Time", style="cyan")
    domain_table = Table(show_header=False, box=None, pad_edge=False)
    domain_table.add_column("Field", style="bold")
    domain_table.add_column("Value")
    domain_table.add_row("Input Domain", report.domain.input_domain)
    domain_table.add_row("Registrable Domain", report.domain.registrable_domain)
    domain_table.add_row("Source", report.domain.input_source)
    domain_table.add_row("Query Time (UTC)", report.domain.query_time_utc.isoformat())
    console.print(domain_table)
    console.print()

    console.print("DNS Records", style="cyan")
    dns_table = Table(show_header=False, box=None, pad_edge=False)
    dns_table.add_column("Type", style="bold")
    dns_table.add_column("Value")
    dns_table.add_row("A", _join_values(report.dns.a))
    dns_table.add_row("AAAA", _join_values(report.dns.aaaa))
    dns_table.add_row("NS", _join_values(report.dns.ns))
    dns_table.add_row("MX", _join_values(report.dns.mx))
    dns_table.add_row("TXT", _join_values(report.dns.txt))
    dns_table.add_row("CAA", _join_values(report.dns.caa))
    dns_table.add_row("SOA", _join_values(report.dns.soa))
    dns_table.add_row("Errors", _join_errors(report.dns.errors))
    console.print(dns_table)
    console.print()

    console.print("RDAP", style="cyan")
    rdap_table = Table(show_header=False, box=None, pad_edge=False)
    rdap_table.add_column("Field", style="bold")
    rdap_table.add_column("Value")
    rdap_table.add_row("Registrar", _scalar_value(report.rdap.registrar))
    rdap_table.add_row("Created At", _scalar_value(report.rdap.created_at))
    rdap_table.add_row("Expires At", _scalar_value(report.rdap.expires_at))
    rdap_table.add_row("Status", _join_values(report.rdap.status))
    rdap_table.add_row("Name Servers", _join_values(report.rdap.nameservers))
    rdap_table.add_row("Registrant Org", _scalar_value(report.rdap.registrant_org))
    rdap_table.add_row("Country", _scalar_value(report.rdap.country))
    rdap_table.add_row("Error", _scalar_value(report.rdap.error))
    console.print(rdap_table)
    console.print()

    console.print("Summary", style="cyan")
    summary_table = Table(show_header=False, box=None, pad_edge=False)
    summary_table.add_column("Field", style="bold")
    summary_table.add_column("Value")
    summary_table.add_row("DNS Success", str(report.summary.dns_success))
    summary_table.add_row("RDAP Success", str(report.summary.rdap_success))
    summary_table.add_row("Partial Failure", str(report.summary.partial_failure))
    summary_table.add_row("Notes", _join_values(report.summary.notes))
    summary_table.add_row("Exit Code", str(report.summary.exit_code))
    console.print(summary_table)


def format_json_report(report: DomainReportOutput) -> str:
    """Render JSON output with stable keys and explicit empty values."""

    return report_to_json(report)


def _join_values(values: list[str]) -> str | Text:
    if not values:
        return _missing_text()
    return ", ".join(values)


def _join_errors(errors: dict[str, str]) -> str | Text:
    if not errors:
        return _missing_text()
    return "; ".join(f"{key}: {value}" for key, value in sorted(errors.items()))


def _scalar_value(value: str) -> str | Text:
    if value == "":
        return _missing_text()
    return value


def _missing_text() -> Text:
    return Text(EMPTY_PLACEHOLDER, style="grey50")
