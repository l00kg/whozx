"""Domain-specific exceptions and CLI exit-code mapping."""

from __future__ import annotations


class WhozxError(Exception):
    """Base error for expected whozx failures."""

    def __init__(self, message: str, exit_code: int = 1) -> None:
        super().__init__(message)
        self.message = message
        self.exit_code = exit_code

    def __str__(self) -> str:
        return self.message


class InputError(WhozxError):
    """Raised for missing or invalid input."""


class UnsupportedDomainError(WhozxError):
    """Raised when the input uses unsupported domain formats."""


class DomainResolutionError(WhozxError):
    """Raised when registrable-domain extraction fails."""


class ResolverInputError(InputError):
    """Raised when the DNS resolver override is malformed."""


class ResolverConfigurationError(WhozxError):
    """Raised when a resolver override cannot be configured."""


class UpstreamLookupError(WhozxError):
    """Raised when upstream queries fail irrecoverably."""
