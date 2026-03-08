"""Pydantic models for query input and report output."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class QueryInput(BaseModel):
    """Normalized query parameters for one CLI invocation."""

    model_config = ConfigDict(extra="forbid")

    raw_input: str
    input_source: str = Field(pattern="^(arg|stdin)$")
    json_output: bool = False
    retry_count: int = Field(default=0, ge=0, le=5)
    retry_delay_seconds: float = Field(default=0.5, ge=0.0, le=10.0)
    requested_at_utc: datetime


class DomainMetadata(BaseModel):
    """Metadata for the resolved domain target."""

    model_config = ConfigDict(extra="forbid")

    input_domain: str
    registrable_domain: str
    is_transformed: bool
    input_source: str = Field(pattern="^(arg|stdin)$")
    query_time_utc: datetime


class DNSRecordSet(BaseModel):
    """DNS records and per-record lookup errors."""

    model_config = ConfigDict(extra="forbid")

    a: list[str] = Field(default_factory=list)
    aaaa: list[str] = Field(default_factory=list)
    ns: list[str] = Field(default_factory=list)
    mx: list[str] = Field(default_factory=list)
    txt: list[str] = Field(default_factory=list)
    caa: list[str] = Field(default_factory=list)
    soa: list[str] = Field(default_factory=list)
    errors: dict[str, str] = Field(default_factory=dict)


class RDAPReport(BaseModel):
    """RDAP response normalized for report output."""

    model_config = ConfigDict(extra="forbid")

    registrar: str = ""
    created_at: str = ""
    expires_at: str = ""
    status: list[str] = Field(default_factory=list)
    nameservers: list[str] = Field(default_factory=list)
    registrant_org: str = ""
    country: str = ""
    error: str = ""


class Summary(BaseModel):
    """Summary status for downstream UX and exit code decisions."""

    model_config = ConfigDict(extra="forbid")

    dns_success: bool
    rdap_success: bool
    partial_failure: bool
    notes: list[str] = Field(default_factory=list)
    exit_code: int = Field(ge=0, le=1)


class DomainReportOutput(BaseModel):
    """Canonical output payload for text and JSON modes."""

    model_config = ConfigDict(extra="forbid")

    domain: DomainMetadata
    dns: DNSRecordSet
    rdap: RDAPReport
    summary: Summary


def report_to_json(report: DomainReportOutput) -> str:
    """Serialize a report with stable keys suitable for CLI JSON output."""

    return report.model_dump_json(indent=2, exclude_none=False)
