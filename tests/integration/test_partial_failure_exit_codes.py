"""Integration tests for exit-code behavior under partial/all failure."""

from __future__ import annotations

from typer.testing import CliRunner

from whozx.cli import app
from whozx.models import DNSRecordSet, RDAPReport

runner = CliRunner()


def test_exit_code_zero_when_partial_success(monkeypatch, make_report):
    report = make_report(
        dns=DNSRecordSet(a=["93.184.216.34"]),
        rdap=RDAPReport(error="rdap failed"),
    )
    monkeypatch.setattr("whozx.cli.build_domain_report", lambda query_input: report)

    result = runner.invoke(app, ["example.com"])

    assert result.exit_code == 0


def test_exit_code_non_zero_when_all_sources_fail(monkeypatch, make_report):
    report = make_report(
        dns=DNSRecordSet(
            errors={
                "A": "timeout",
                "AAAA": "timeout",
                "NS": "timeout",
                "MX": "timeout",
                "TXT": "timeout",
                "CAA": "timeout",
                "SOA": "timeout",
            }
        ),
        rdap=RDAPReport(error="rdap failed"),
    )
    monkeypatch.setattr("whozx.cli.build_domain_report", lambda query_input: report)

    result = runner.invoke(app, ["example.com"])

    assert result.exit_code == 1
