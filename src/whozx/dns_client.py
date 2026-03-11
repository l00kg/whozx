"""DNS lookup client built on dnspython."""

from __future__ import annotations

import ipaddress
import socket

import dns.exception
import dns.resolver

from whozx.config import DEFAULT_DNS_PORT, DEFAULT_TIMEOUT_SECONDS, DNS_RECORD_TYPES
from whozx.models import DNSRecordSet
from whozx.retry import run_with_retry


class DNSClient:
    """Fetch DNS record sets with per-record failure isolation."""

    def __init__(
        self,
        resolver: dns.resolver.Resolver | None = None,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        resolver_host: str | None = None,
        resolver_port: int = DEFAULT_DNS_PORT,
    ) -> None:
        self._resolver_host = resolver_host
        self._resolver_port = resolver_port
        self._override_configured = False
        self._resolver_display = (
            f"{resolver_host}:{resolver_port}" if resolver_host is not None else ""
        )

        if resolver is not None:
            self.resolver = resolver
        elif resolver_host is not None:
            self.resolver = dns.resolver.Resolver(configure=False)
        else:
            self.resolver = dns.resolver.Resolver()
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

        override_error = self._configure_override_resolver()
        if override_error is not None:
            for record_type in DNS_RECORD_TYPES:
                key = record_type.lower()
                errors[key] = override_error
            return DNSRecordSet(**result, errors=errors)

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

    def _configure_override_resolver(self) -> str | None:
        if self._resolver_host is None or self._override_configured:
            return None

        try:
            nameservers = self._resolve_nameserver_ips(self._resolver_host)
        except OSError as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return f"Resolver {self._resolver_display} failed: {detail}"

        self.resolver.nameservers = nameservers
        self.resolver.nameserver_ports = {
            nameserver: self._resolver_port for nameserver in nameservers
        }
        self._override_configured = True
        return None

    @staticmethod
    def _resolve_nameserver_ips(host: str) -> list[str]:
        try:
            ipaddress.ip_address(host)
            return [host]
        except ValueError:
            pass

        candidates: list[str] = []
        infos = socket.getaddrinfo(host, None, type=socket.SOCK_DGRAM)
        for info in infos:
            ip = info[4][0]
            if ip not in candidates:
                candidates.append(ip)

        if not candidates:
            raise OSError(f"No IP addresses resolved for resolver '{host}'.")
        return candidates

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
