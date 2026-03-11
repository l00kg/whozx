"""Report orchestration across input normalization, DNS, and RDAP."""

from __future__ import annotations

from datetime import UTC, datetime

from whozx.config import DEFAULT_DNS_PORT, DEFAULT_RESOLVER_DISPLAY, DNS_RECORD_TYPES
from whozx.dns_client import DNSClient
from whozx.extract import resolve_registrable_domain
from whozx.input_parser import parse_dns_server_override, validate_ascii_domain
from whozx.models import (
    DNSRecordSet,
    DNSResolverSelection,
    DomainMetadata,
    DomainReportOutput,
    QueryInput,
)
from whozx.rdap_client import RDAPClient


def build_domain_report(
    query_input: QueryInput,
    dns_client: DNSClient | None = None,
    rdap_client: RDAPClient | None = None,
) -> DomainReportOutput:
    """Build canonical report output with partial-failure tolerance."""

    input_domain = validate_ascii_domain(query_input.raw_input)
    registrable_domain, transformed = resolve_registrable_domain(input_domain)
    resolver_selection = _build_resolver_selection(query_input.dns_server_raw)

    dns_lookup = dns_client or _dns_client_for_selection(resolver_selection)
    rdap_lookup = rdap_client or RDAPClient()

    dns_report = dns_lookup.query_domain(
        domain=registrable_domain,
        retry_count=query_input.retry_count,
        retry_delay_seconds=query_input.retry_delay_seconds,
    )

    rdap_report = rdap_lookup.lookup_domain(
        domain=registrable_domain,
        retry_count=query_input.retry_count,
        retry_delay_seconds=query_input.retry_delay_seconds,
    )

    domain_metadata = DomainMetadata(
        input_domain=input_domain,
        registrable_domain=registrable_domain,
        is_transformed=transformed,
        input_source=query_input.input_source,
        query_time_utc=datetime.now(UTC),
    )

    return DomainReportOutput(
        domain=domain_metadata,
        resolver=resolver_selection,
        dns=dns_report,
        rdap=rdap_report,
    )


def _build_resolver_selection(dns_server_raw: str) -> DNSResolverSelection:
    parsed = parse_dns_server_override(dns_server_raw or None)
    if parsed is None:
        return DNSResolverSelection(
            mode="default",
            display_value=DEFAULT_RESOLVER_DISPLAY,
        )

    host, port, display = parsed
    return DNSResolverSelection(
        mode="override",
        host=host,
        port=port,
        display_value=display,
    )


def _dns_client_for_selection(selection: DNSResolverSelection) -> DNSClient:
    if selection.mode == "override":
        return DNSClient(
            resolver_host=selection.host,
            resolver_port=selection.port or DEFAULT_DNS_PORT,
        )
    return DNSClient()


def report_exit_code(report: DomainReportOutput) -> int:
    """Map report contents to the CLI exit code."""

    dns_success = _dns_success(report.dns)
    rdap_success = report.rdap.error == ""
    return 0 if dns_success or rdap_success else 1


def _dns_success(dns_report: DNSRecordSet) -> bool:
    value_fields = [
        dns_report.a,
        dns_report.aaaa,
        dns_report.ns,
        dns_report.mx,
        dns_report.txt,
        dns_report.caa,
        dns_report.soa,
    ]
    if any(field for field in value_fields):
        return True

    return len(dns_report.errors) < len(DNS_RECORD_TYPES)
