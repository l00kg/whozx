"""Integration tests for unreachable resolver override behavior."""

from __future__ import annotations

import json

from typer.testing import CliRunner

from whozx.cli import app
from whozx.models import RDAPReport

runner = CliRunner()


def test_cli_reports_dns_failures_when_override_resolver_unreachable(monkeypatch):
    monkeypatch.setattr(
        "whozx.dns_client.DNSClient._resolve_nameserver_ips",
        lambda self, host: (_ for _ in ()).throw(OSError("host unreachable")),
    )
    monkeypatch.setattr(
        "whozx.report.RDAPClient.lookup_domain",
        lambda self, domain, retry_count=0, retry_delay_seconds=0.5: RDAPReport(
            registrar="Example Registrar",
            status=["active"],
        ),
    )

    result = runner.invoke(app, ["-r", "google.dns:5300", "example.com", "--json"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["resolver"]["mode"] == "override"
    assert payload["resolver"]["display_value"] == "google.dns:5300"
    assert payload["rdap"]["error"] == ""
    assert payload["dns"]["a"] == []
    assert "google.dns:5300" in payload["dns"]["errors"]["a"]
