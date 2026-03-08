"""Registrable-domain extraction utilities."""

from __future__ import annotations

from tld import get_fld

from whozx.errors import DomainResolutionError


def resolve_registrable_domain(input_domain: str) -> tuple[str, bool]:
    """Resolve and normalize registrable domain using public suffix rules."""

    try:
        registrable = get_fld(input_domain, fix_protocol=True, fail_silently=False)
    except Exception as exc:  # pragma: no cover - tld raises varied errors
        raise DomainResolutionError(
            f"Unable to extract registrable domain from '{input_domain}'."
        ) from exc

    if not registrable:
        raise DomainResolutionError(
            f"Unable to extract registrable domain from '{input_domain}'."
        )

    normalized = registrable.lower().rstrip(".")
    transformed = normalized != input_domain.lower().rstrip(".")
    return normalized, transformed
