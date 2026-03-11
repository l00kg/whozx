"""CLI input reading and domain token validation."""

from __future__ import annotations

import ipaddress
import re
import sys
from typing import TextIO

from whozx.config import DEFAULT_DNS_PORT
from whozx.errors import InputError, ResolverInputError, UnsupportedDomainError

LABEL_PATTERN = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
HOSTNAME_PATTERN = re.compile(
    r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)*$"
)


def read_raw_input(
    domain_arg: str | None,
    stdin: TextIO | None = None,
) -> tuple[str, str]:
    """Resolve input source with argument priority over stdin."""

    if domain_arg is not None and domain_arg.strip():
        return domain_arg.strip(), "arg"

    input_stream = stdin or sys.stdin
    if input_stream.isatty():
        raise InputError(
            "Domain input is required. Pass a domain argument or pipe one via stdin."
        )

    piped = input_stream.read().strip()
    if not piped:
        raise InputError("Stdin was provided but no domain value was found.")

    return piped, "stdin"


def validate_ascii_domain(domain: str) -> str:
    """Validate ASCII-only hostname-like input and normalize casing."""

    normalized = domain.strip().lower().rstrip(".")
    if not normalized:
        raise InputError("Domain input cannot be empty.")

    try:
        normalized.encode("ascii")
    except UnicodeEncodeError as exc:
        raise UnsupportedDomainError(
            "Only ASCII domain input is supported; IDN/unicode input is not supported."
        ) from exc

    if len(normalized) > 253 or ".." in normalized:
        raise InputError("Invalid domain format.")

    labels = normalized.split(".")
    if len(labels) < 2:
        raise InputError("Invalid domain format.")

    for label in labels:
        if not LABEL_PATTERN.fullmatch(label):
            raise InputError("Invalid domain format.")
        if label.startswith("xn--"):
            raise UnsupportedDomainError(
                "Punycode/IDN domain input is not supported for this command."
            )

    return normalized


def parse_dns_server_override(
    resolver_value: str | None,
) -> tuple[str, int, str] | None:
    """Parse resolver override in [ip/hostname][:port] format."""

    if resolver_value is None:
        return None

    raw = resolver_value.strip()
    if raw == "":
        raise ResolverInputError(
            "Resolver value cannot be empty. Use format [ip/hostname][:port]."
        )
    if any(char.isspace() for char in raw):
        raise ResolverInputError(
            "Resolver value cannot contain whitespace. Use format [ip/hostname][:port]."
        )

    host: str
    port: int
    if raw.startswith("["):
        host, port = _parse_bracketed_resolver(raw)
    else:
        host, port = _parse_unbracketed_resolver(raw)

    normalized_host = _normalize_resolver_host(host)
    return normalized_host, port, _format_resolver_display(normalized_host, port)


def _parse_bracketed_resolver(value: str) -> tuple[str, int]:
    match = re.fullmatch(r"\[(?P<host>[^\]]+)\](?::(?P<port>\d{1,5}))?", value)
    if match is None:
        raise ResolverInputError(
            "Invalid resolver format. Use [ip/hostname][:port]."
        )

    host = match.group("host")
    port_str = match.group("port")
    port = _parse_port(port_str) if port_str is not None else DEFAULT_DNS_PORT
    return host, port


def _parse_unbracketed_resolver(value: str) -> tuple[str, int]:
    # One colon is interpreted as host:port; multi-colon values are IPv6 literals.
    if value.count(":") == 1:
        host, port_str = value.rsplit(":", 1)
        if host == "":
            raise ResolverInputError(
                "Resolver host is required. Use [ip/hostname][:port]."
            )
        return host, _parse_port(port_str)

    return value, DEFAULT_DNS_PORT


def _parse_port(value: str) -> int:
    if value == "":
        raise ResolverInputError("Resolver port cannot be empty.")
    try:
        port = int(value)
    except ValueError as exc:
        raise ResolverInputError("Resolver port must be a valid integer.") from exc
    if not 1 <= port <= 65535:
        raise ResolverInputError("Resolver port must be between 1 and 65535.")
    return port


def _normalize_resolver_host(host: str) -> str:
    normalized = host.strip().rstrip(".").lower()
    if normalized == "":
        raise ResolverInputError("Resolver host cannot be empty.")

    try:
        ipaddress.ip_address(normalized)
        return normalized
    except ValueError:
        pass

    if not HOSTNAME_PATTERN.fullmatch(normalized):
        raise ResolverInputError(
            "Resolver host must be a valid IP address or hostname."
        )
    return normalized


def _format_resolver_display(host: str, port: int) -> str:
    try:
        parsed_ip = ipaddress.ip_address(host)
        if parsed_ip.version == 6:
            return f"[{host}]:{port}"
    except ValueError:
        pass
    return f"{host}:{port}"
