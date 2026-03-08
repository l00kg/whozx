"""CLI input reading and domain token validation."""

from __future__ import annotations

import re
import sys
from typing import TextIO

from whozx.errors import InputError, UnsupportedDomainError

LABEL_PATTERN = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")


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
