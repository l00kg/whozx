"""Unit tests for DNS client behavior."""

from __future__ import annotations

import socket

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


def test_query_domain_uses_override_resolver_ips(monkeypatch):
    client = DNSClient(resolver_host="resolver.test", resolver_port=5353)

    monkeypatch.setattr(
        client,
        "_resolve_nameserver_ips",
        lambda host: ["1.1.1.1", "8.8.8.8"],
    )
    monkeypatch.setattr(client, "_query_record", lambda domain, record_type: [])

    client.query_domain("example.com")

    assert client.resolver.nameservers == ["1.1.1.1", "8.8.8.8"]
    assert client.resolver.nameserver_ports["1.1.1.1"] == 5353
    assert client.resolver.nameserver_ports["8.8.8.8"] == 5353


def test_query_domain_reports_override_resolution_error(monkeypatch):
    client = DNSClient(resolver_host="resolver.test", resolver_port=53)

    def fail_resolve(host: str):
        raise OSError("name resolution failed")

    monkeypatch.setattr(client, "_resolve_nameserver_ips", fail_resolve)

    report = client.query_domain("example.com")

    assert report.a == []
    assert report.mx == []
    assert "resolver.test:53" in report.errors["a"]


def test_resolve_nameserver_ips_keeps_ip_literal():
    assert DNSClient._resolve_nameserver_ips("8.8.8.8") == ["8.8.8.8"]


def test_resolve_nameserver_ips_uses_socket_for_hostname(monkeypatch):
    def fake_getaddrinfo(host: str, port, type: int):
        assert host == "google.dns"
        assert port is None
        assert type == socket.SOCK_DGRAM
        return [
            (socket.AF_INET, socket.SOCK_DGRAM, 0, "", ("8.8.8.8", 0)),
            (socket.AF_INET, socket.SOCK_DGRAM, 0, "", ("8.8.4.4", 0)),
            (socket.AF_INET, socket.SOCK_DGRAM, 0, "", ("8.8.8.8", 0)),
        ]

    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)

    assert DNSClient._resolve_nameserver_ips("google.dns") == ["8.8.8.8", "8.8.4.4"]
