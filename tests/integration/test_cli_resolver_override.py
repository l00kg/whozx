"""Integration tests for resolver override CLI behavior."""

from __future__ import annotations

import json

from typer.testing import CliRunner

from whozx.cli import app
from whozx.models import DNSResolverSelection

runner = CliRunner()


def test_cli_accepts_resolver_override_and_outputs_resolver(monkeypatch, make_report):
    captured: dict[str, str] = {}
    report = make_report(
        resolver=DNSResolverSelection(
            mode="override",
            host="8.8.8.8",
            port=53,
            display_value="8.8.8.8:53",
        )
    )

    def fake_build(query_input):
        captured["dns_server_raw"] = query_input.dns_server_raw
        return report

    monkeypatch.setattr("whozx.cli.build_domain_report", fake_build)

    result = runner.invoke(app, ["-r", "8.8.8.8", "example.com", "--json"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert captured["dns_server_raw"] == "8.8.8.8"
    assert payload["resolver"]["mode"] == "override"
    assert payload["resolver"]["display_value"] == "8.8.8.8:53"
