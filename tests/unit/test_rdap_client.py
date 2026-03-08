"""Unit tests for RDAP mapping and failure behavior."""

from __future__ import annotations

from whozx.config import RDAP_BOOTSTRAP_URL
from whozx.rdap_client import RDAPClient


def test_lookup_domain_maps_expected_fields(monkeypatch):
    client = RDAPClient()

    bootstrap_payload = {
        "services": [
            [["com"], ["https://rdap.example.com"]],
        ]
    }
    rdap_payload = {
        "status": ["active"],
        "events": [
            {"eventAction": "registration", "eventDate": "1995-08-14T04:00:00Z"},
            {"eventAction": "expiration", "eventDate": "2030-08-13T04:00:00Z"},
        ],
        "nameservers": [{"ldhName": "a.iana-servers.net"}],
        "entities": [
            {
                "roles": ["registrar"],
                "vcardArray": [
                    "vcard",
                    [["fn", {}, "text", "Example Registrar"]],
                ],
            },
            {
                "roles": ["registrant"],
                "vcardArray": [
                    "vcard",
                    [
                        ["org", {}, "text", "Example Org"],
                        ["adr", {}, "text", ["", "", "", "", "", "", "US"]],
                    ],
                ],
            },
        ],
    }

    def fake_fetch(url: str):
        if url == RDAP_BOOTSTRAP_URL:
            return bootstrap_payload
        return rdap_payload

    monkeypatch.setattr(client, "_fetch_json", fake_fetch)

    report = client.lookup_domain("example.com")

    assert report.error == ""
    assert report.registrar == "Example Registrar"
    assert report.created_at == "1995-08-14T04:00:00Z"
    assert report.expires_at == "2030-08-13T04:00:00Z"
    assert report.registrant_org == "Example Org"
    assert report.country == "US"


def test_lookup_domain_returns_error_when_fetch_fails(monkeypatch):
    client = RDAPClient()

    def failing_fetch(url: str):
        raise TimeoutError("rdap timeout")

    monkeypatch.setattr(client, "_fetch_json", failing_fetch)

    report = client.lookup_domain("example.com")

    assert "rdap timeout" in report.error
