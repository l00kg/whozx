"""Report orchestration across input normalization, DNS, and RDAP."""

from __future__ import annotations

from datetime import UTC, datetime

from whozx.config import DNS_RECORD_TYPES
from whozx.dns_client import DNSClient
from whozx.extract import resolve_registrable_domain
from whozx.input_parser import validate_ascii_domain
from whozx.models import (
    DNSRecordSet,
    DomainMetadata,
    DomainReportOutput,
    QueryInput,
    RDAPReport,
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

    dns_lookup = dns_client or DNSClient()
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
        dns=dns_report,
        rdap=rdap_report,
    )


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
