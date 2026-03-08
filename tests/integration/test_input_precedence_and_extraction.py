"""Integration tests for domain extraction and input precedence."""

from __future__ import annotations

from typer.testing import CliRunner

from whozx.cli import app
from whozx.models import DNSRecordSet, RDAPReport

runner = CliRunner()


def test_subdomain_input_is_resolved_to_registrable_domain(monkeypatch):
    def fake_dns(
        self,
        domain: str,
        retry_count: int = 0,
        retry_delay_seconds: float = 0.5,
    ):
        assert domain == "example.com"
        return DNSRecordSet(a=["93.184.216.34"])

    def fake_rdap(
        self,
        domain: str,
        retry_count: int = 0,
        retry_delay_seconds: float = 0.5,
    ):
        assert domain == "example.com"
        return RDAPReport(registrar="Example Registrar", status=["active"])

    monkeypatch.setattr("whozx.report.DNSClient.query_domain", fake_dns)
    monkeypatch.setattr("whozx.report.RDAPClient.lookup_domain", fake_rdap)

    result = runner.invoke(app, ["a.example.com"])

    assert result.exit_code == 0
    assert "Registrable Domain" in result.stdout
    assert "example.com" in result.stdout


def test_argument_input_has_precedence_over_stdin(monkeypatch, make_report):
    captured: dict[str, str] = {}

    def fake_build(query_input):
        captured["raw_input"] = query_input.raw_input
        return make_report()

    monkeypatch.setattr("whozx.cli.build_domain_report", fake_build)

    result = runner.invoke(app, ["example.com"], input="other.example.com\n")

    assert result.exit_code == 0
    assert captured["raw_input"] == "example.com"
