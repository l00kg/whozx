"""Unit tests for DNS client behavior."""

from __future__ import annotations

import dns.exception

from whozx.dns_client import DNSClient


def test_query_domain_captures_partial_failures(monkeypatch):
    client = DNSClient()

    def fake_query(domain: str, record_type: str):
        if record_type == "A":
            return ["93.184.216.34"]
        if record_type == "AAAA":
            raise dns.exception.Timeout("dns timeout")
        return []

    monkeypatch.setattr(client, "_query_record", fake_query)

    report = client.query_domain("example.com")

    assert report.a == ["93.184.216.34"]
    assert report.aaaa == []
    assert report.errors["aaaa"] == "dns timeout"


def test_query_domain_when_all_queries_fail(monkeypatch):
    client = DNSClient()

    def always_fail(domain: str, record_type: str):
        raise dns.exception.Timeout("timeout")

    monkeypatch.setattr(client, "_query_record", always_fail)

    report = client.query_domain("example.com")

    assert report.a == []
    assert report.ns == []
    assert len(report.errors) == 7
