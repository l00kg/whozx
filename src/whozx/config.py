"""Shared configuration constants for whozx."""

from __future__ import annotations

DNS_RECORD_TYPES: tuple[str, ...] = (
    "A",
    "AAAA",
    "NS",
    "MX",
    "TXT",
    "CAA",
    "SOA",
)

DEFAULT_TIMEOUT_SECONDS = 2.5
DEFAULT_RETRY_COUNT = 0
DEFAULT_RETRY_DELAY_SECONDS = 0.5
MAX_RETRY_COUNT = 5
MAX_RETRY_DELAY_SECONDS = 10.0
DEFAULT_DNS_PORT = 53
DEFAULT_RESOLVER_DISPLAY = "system-default"
EMPTY_PLACEHOLDER = "N/A"
RDAP_BOOTSTRAP_URL = "https://data.iana.org/rdap/dns.json"
