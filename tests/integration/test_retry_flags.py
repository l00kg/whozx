"""Integration tests for retry flag propagation."""

from __future__ import annotations

from typer.testing import CliRunner

from whozx.cli import app

runner = CliRunner()


def test_retry_flags_are_passed_into_query_input(monkeypatch, make_report):
    captured: dict[str, float] = {}

    def fake_build(query_input):
        captured["retry_count"] = query_input.retry_count
        captured["retry_delay_seconds"] = query_input.retry_delay_seconds
        return make_report()

    monkeypatch.setattr("whozx.cli.build_domain_report", fake_build)

    result = runner.invoke(
        app,
        ["example.com", "--retry", "2", "--retry-delay", "0.75"],
    )

    assert result.exit_code == 0
    assert captured == {"retry_count": 2, "retry_delay_seconds": 0.75}
