"""Unit tests for resolver-input parsing and validation."""

from __future__ import annotations

import pytest

from whozx.config import DEFAULT_DNS_PORT
from whozx.errors import ResolverInputError
from whozx.input_parser import parse_dns_server_override


def test_parse_dns_server_override_accepts_ipv4_with_default_port():
    parsed = parse_dns_server_override("8.8.8.8")

    assert parsed == ("8.8.8.8", DEFAULT_DNS_PORT, f"8.8.8.8:{DEFAULT_DNS_PORT}")


def test_parse_dns_server_override_accepts_hostname_with_port():
    parsed = parse_dns_server_override("Google.DNS:5353")

    assert parsed == ("google.dns", 5353, "google.dns:5353")


def test_parse_dns_server_override_accepts_bracketed_ipv6():
    parsed = parse_dns_server_override("[2001:4860:4860::8888]:5300")

    assert parsed == (
        "2001:4860:4860::8888",
        5300,
        "[2001:4860:4860::8888]:5300",
    )


def test_parse_dns_server_override_rejects_empty_value():
    with pytest.raises(ResolverInputError):
        parse_dns_server_override(" ")


def test_parse_dns_server_override_rejects_missing_host():
    with pytest.raises(ResolverInputError):
        parse_dns_server_override(":53")


def test_parse_dns_server_override_rejects_invalid_port():
    with pytest.raises(ResolverInputError):
        parse_dns_server_override("8.8.8.8:99999")


def test_parse_dns_server_override_rejects_invalid_hostname():
    with pytest.raises(ResolverInputError):
        parse_dns_server_override("bad_host:53")
