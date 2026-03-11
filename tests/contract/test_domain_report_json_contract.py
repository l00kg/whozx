"""Contract test for JSON output against OpenAPI-required structure."""

from __future__ import annotations

import json
from pathlib import Path

from jsonschema import validate
from typer.testing import CliRunner

from whozx.cli import app

runner = CliRunner()
CONTRACT_PATH = Path("/whozx/specs/001-whozx-cli-spec/spec.md")


def test_json_output_conforms_to_required_contract_shape(monkeypatch, make_report):
    monkeypatch.setattr("whozx.cli.build_domain_report", lambda _: make_report())

    result = runner.invoke(app, ["example.com", "--json"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)

    schema = {
        "type": "object",
        "required": ["domain", "resolver", "dns", "rdap"],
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
            "resolver": {
                "type": "object",
                "required": ["mode", "display_value", "host", "port"],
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
        },
    }
    validate(instance=payload, schema=schema)

    contract_text = CONTRACT_PATH.read_text(encoding="utf-8")
    assert "system MUST provide a JSON structured output mode" in contract_text
    assert "summary" not in json.dumps(payload)
