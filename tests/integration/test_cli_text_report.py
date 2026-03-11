"""Integration test for text report output path."""

from __future__ import annotations

from typer.testing import CliRunner

from whozx.cli import app

runner = CliRunner()


def test_cli_text_report_sections(monkeypatch, make_report):
    report = make_report()
    monkeypatch.setattr("whozx.cli.build_domain_report", lambda query_input: report)

    result = runner.invoke(app, ["example.com"])

    assert result.exit_code == 0
    assert "Domain/Query Time" in result.stdout
    assert "DNS Records" in result.stdout
    assert "RDAP" in result.stdout
    assert "Resolver Mode" in result.stdout
    assert "DNS Resolver" in result.stdout
    assert "Summary" not in result.stdout
