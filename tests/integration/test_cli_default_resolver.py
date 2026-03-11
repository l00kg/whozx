"""Integration tests for default resolver behavior when -r is omitted."""

from __future__ import annotations

import json

from typer.testing import CliRunner

from whozx.cli import app

runner = CliRunner()


def test_cli_keeps_default_resolver_when_override_not_provided(
    monkeypatch,
    make_report,
):
    captured: dict[str, str] = {}

    def fake_build(query_input):
        captured["dns_server_raw"] = query_input.dns_server_raw
        return make_report()

    monkeypatch.setattr("whozx.cli.build_domain_report", fake_build)

    result = runner.invoke(app, ["example.com", "--json"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert captured["dns_server_raw"] == ""
    assert payload["resolver"]["mode"] == "default"
    assert payload["resolver"]["display_value"] == "system-default"
