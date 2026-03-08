"""DNS lookup client built on dnspython."""

from __future__ import annotations

import dns.exception
import dns.resolver

from whozx.config import DEFAULT_TIMEOUT_SECONDS, DNS_RECORD_TYPES
from whozx.models import DNSRecordSet
from whozx.retry import run_with_retry


class DNSClient:
    """Fetch DNS record sets with per-record failure isolation."""

    def __init__(
        self,
        resolver: dns.resolver.Resolver | None = None,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        self.resolver = resolver or dns.resolver.Resolver()
        self.resolver.timeout = timeout_seconds
        self.resolver.lifetime = timeout_seconds

    def query_domain(
        self,
        domain: str,
        retry_count: int = 0,
        retry_delay_seconds: float = 0.5,
    ) -> DNSRecordSet:
        """Query supported DNS record types for a registrable domain."""

        result: dict[str, list[str]] = {
            "a": [],
            "aaaa": [],
            "ns": [],
            "mx": [],
            "txt": [],
            "caa": [],
            "soa": [],
        }
        errors: dict[str, str] = {}

        for record_type in DNS_RECORD_TYPES:
            key = record_type.lower()
            try:
                values = run_with_retry(
                    operation=lambda record=record_type: self._query_record(
                        domain,
                        record,
                    ),
                    retry_count=retry_count,
                    retry_delay_seconds=retry_delay_seconds,
                    retry_on=(dns.exception.Timeout, TimeoutError),
                )
                result[key] = values
            except (
                dns.resolver.NXDOMAIN,
                dns.resolver.YXDOMAIN,
                dns.resolver.NoNameservers,
                dns.exception.Timeout,
                dns.exception.DNSException,
                TimeoutError,
            ) as exc:
                errors[key] = str(exc) or exc.__class__.__name__
                result[key] = []

        return DNSRecordSet(**result, errors=errors)

    def _query_record(self, domain: str, record_type: str) -> list[str]:
        answers = self.resolver.resolve(
            domain,
            record_type,
            raise_on_no_answer=False,
        )
        if answers.rrset is None:
            return []
        return [self._normalize_answer(answer, record_type) for answer in answers]

    @staticmethod
    def _normalize_answer(answer: object, record_type: str) -> str:
        if record_type in {"A", "AAAA", "CAA", "SOA"}:
            return str(answer)
        if record_type == "NS":
            return str(answer).rstrip(".")
        if record_type == "MX":
            preference = getattr(answer, "preference", "")
            exchange = str(getattr(answer, "exchange", answer)).rstrip(".")
            return f"{preference} {exchange}".strip()
        if record_type == "TXT":
            text = str(answer)
            if text.startswith('"') and text.endswith('"'):
                return text[1:-1]
            return text
        return str(answer)
