"""Integration test for JSON output stability."""

from __future__ import annotations

import json

from typer.testing import CliRunner

from whozx.cli import app
from whozx.models import DNSRecordSet, RDAPReport, Summary

runner = CliRunner()


def test_cli_json_output_has_stable_keys(monkeypatch, make_report):
    report = make_report(
        dns=DNSRecordSet(),
        rdap=RDAPReport(),
        summary=Summary(
            dns_success=False,
            rdap_success=False,
            partial_failure=True,
            notes=["all sources failed"],
            exit_code=1,
        ),
    )
    monkeypatch.setattr("whozx.cli.build_domain_report", lambda query_input: report)

    result = runner.invoke(app, ["example.com", "--json"])

    assert result.exit_code == 1
    payload = json.loads(result.stdout)
    assert set(payload.keys()) == {"domain", "dns", "rdap", "summary"}
    assert payload["dns"]["a"] == []
    assert payload["rdap"]["registrar"] == ""
