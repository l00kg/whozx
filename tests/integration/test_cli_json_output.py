"""Integration test for JSON output stability."""

from __future__ import annotations

import json

from typer.testing import CliRunner

from whozx.cli import app
from whozx.models import DNSRecordSet, RDAPReport

runner = CliRunner()


def test_cli_json_output_has_stable_keys(monkeypatch, make_report):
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

    result = runner.invoke(app, ["example.com", "--json"])

    assert result.exit_code == 1
    payload = json.loads(result.stdout)
    assert set(payload.keys()) == {"domain", "resolver", "dns", "rdap"}
    assert payload["resolver"]["mode"] == "default"
    assert payload["dns"]["a"] == []
    assert payload["rdap"]["registrar"] == ""
