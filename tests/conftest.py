"""Shared test fixtures."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime

import pytest

from whozx.models import (
    DNSRecordSet,
    DomainMetadata,
    DomainReportOutput,
    RDAPReport,
    Summary,
)


@pytest.fixture
def make_report() -> Callable[..., DomainReportOutput]:
    """Build report payloads with overridable sections for tests."""

    def _make(
        *,
        input_domain: str = "example.com",
        registrable_domain: str = "example.com",
        input_source: str = "arg",
        is_transformed: bool = False,
        dns: DNSRecordSet | None = None,
        rdap: RDAPReport | None = None,
        summary: Summary | None = None,
    ) -> DomainReportOutput:
        dns_report = dns or DNSRecordSet(a=["93.184.216.34"], ns=["a.iana-servers.net"])
        rdap_report = rdap or RDAPReport(
            registrar="Example Registrar",
            created_at="1995-08-14T04:00:00Z",
            expires_at="2030-08-13T04:00:00Z",
            status=["active"],
            nameservers=["a.iana-servers.net"],
            registrant_org="Example Org",
            country="US",
            error="",
        )
        summary_report = summary or Summary(
            dns_success=True,
            rdap_success=True,
            partial_failure=False,
            notes=[],
            exit_code=0,
        )
        return DomainReportOutput(
            domain=DomainMetadata(
                input_domain=input_domain,
                registrable_domain=registrable_domain,
                is_transformed=is_transformed,
                input_source=input_source,
                query_time_utc=datetime.now(UTC),
            ),
            dns=dns_report,
            rdap=rdap_report,
            summary=summary_report,
        )

    return _make
