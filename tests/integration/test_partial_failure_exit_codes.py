"""Integration tests for exit-code behavior under partial/all failure."""

from __future__ import annotations

from typer.testing import CliRunner

from whozx.cli import app
from whozx.models import Summary

runner = CliRunner()


def test_exit_code_zero_when_partial_success(monkeypatch, make_report):
    report = make_report(
        summary=Summary(
            dns_success=True,
            rdap_success=False,
            partial_failure=True,
            notes=["rdap failed"],
            exit_code=0,
        )
    )
    monkeypatch.setattr("whozx.cli.build_domain_report", lambda query_input: report)

    result = runner.invoke(app, ["example.com"])

    assert result.exit_code == 0


def test_exit_code_non_zero_when_all_sources_fail(monkeypatch, make_report):
    report = make_report(
        summary=Summary(
            dns_success=False,
            rdap_success=False,
            partial_failure=True,
            notes=["dns failed", "rdap failed"],
            exit_code=1,
        )
    )
    monkeypatch.setattr("whozx.cli.build_domain_report", lambda query_input: report)

    result = runner.invoke(app, ["example.com"])

    assert result.exit_code == 1
