"""Contract test for JSON output against OpenAPI-required structure."""

from __future__ import annotations

import json
from pathlib import Path

from jsonschema import validate
from typer.testing import CliRunner

from whozx.cli import app

runner = CliRunner()
CONTRACT_PATH = Path(
    "/whozx/specs/001-tld-domain-report/contracts/domain-report.openapi.yaml"
)


def test_json_output_conforms_to_required_contract_shape(monkeypatch, make_report):
    monkeypatch.setattr("whozx.cli.build_domain_report", lambda _: make_report())

    result = runner.invoke(app, ["example.com", "--json"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)

    schema = {
        "type": "object",
        "required": ["domain", "dns", "rdap", "summary"],
        "properties": {
            "domain": {
                "type": "object",
                "required": [
                    "input_domain",
                    "registrable_domain",
                    "is_transformed",
                    "input_source",
                    "query_time_utc",
                ],
            },
            "dns": {
                "type": "object",
                "required": ["a", "aaaa", "ns", "mx", "txt", "caa", "soa", "errors"],
            },
            "rdap": {
                "type": "object",
                "required": [
                    "registrar",
                    "created_at",
                    "expires_at",
                    "status",
                    "nameservers",
                    "registrant_org",
                    "country",
                    "error",
                ],
            },
            "summary": {
                "type": "object",
                "required": [
                    "dns_success",
                    "rdap_success",
                    "partial_failure",
                    "notes",
                    "exit_code",
                ],
            },
        },
    }
    validate(instance=payload, schema=schema)

    contract_text = CONTRACT_PATH.read_text(encoding="utf-8")
    assert "/v1/domain-reports" in contract_text
    assert "required: [domain, dns, rdap, summary]" in contract_text
