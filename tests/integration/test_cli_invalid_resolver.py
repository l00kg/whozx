"""Integration tests for malformed resolver override input."""

from __future__ import annotations

from typer.testing import CliRunner

from whozx.cli import app

runner = CliRunner()


def test_cli_rejects_malformed_resolver_override():
    result = runner.invoke(app, ["-r", ":53", "example.com"])

    assert result.exit_code == 1
    assert "Resolver host is required" in result.stdout
